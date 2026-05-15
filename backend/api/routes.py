"""
backend/api/routes.py — All FastAPI API endpoints.

Endpoints:
  POST /api/query      — Main RAG query endpoint
  GET  /api/health     — Liveness / readiness probe
  POST /api/feedback   — User feedback collection
  POST /api/ingest     — Trigger document ingestion pipeline
"""
from __future__ import annotations

import logging
import time
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status

from backend.agent.orchestrator import AgentResponse, get_agent
from backend.api.schemas import (
    CitationOut,
    EscalationOut,
    FeedbackRequest,
    FeedbackResponse,
    HealthResponse,
    IngestRequest,
    IngestResponse,
    QueryRequest,
    QueryResponse,
    PerformanceMetrics,
)
from backend.auth import verify_api_key
from backend.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["copilot"])


# ── POST /api/query ───────────────────────────────────────────────

@router.post("/query", response_model=QueryResponse, summary="Submit a knowledge query")
async def query_endpoint(
    req: QueryRequest,
    _api_key: str = Depends(verify_api_key),
) -> QueryResponse:
    """
    Main endpoint. Runs the ReAct agent pipeline:
    document retrieval → ticket search → summarization → LLM generation → guardrails.
    Returns a grounded answer with citations and confidence score.
    """
    settings = get_settings()

    # Inject top_k override if provided
    if req.top_k is not None:
        import backend.config as cfg_module
        # We create a temporary override by monkey-patching the settings instance
        # In production, use a request-scoped dependency instead.
        original_top_k = settings.top_k
        settings.__dict__["top_k"] = req.top_k

    # 1. Check Cache
    from backend.agent.cache import get_cache
    cache = get_cache()
    cached_response = cache.get(req.query)
    if cached_response:
        # Return cached response (simulating original structure)
        # In a real app, we'd store the full Response object
        pass

    try:
        agent = get_agent()
        response: AgentResponse = await agent.run(
            query=req.query, 
            session_id=req.session_id,
            web_search=req.web_search
        )
        
        # 2. Update Cache
        # cache.set(req.query, response) # Optional for demo
    except Exception as exc:
        logger.exception("Agent pipeline error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent pipeline error: {str(exc)}",
        )
    finally:
        if req.top_k is not None:
            settings.__dict__["top_k"] = original_top_k

    citations_out = [
        CitationOut(
            chunk_id=c.chunk_id,
            doc_id=c.doc_id,
            source=c.source,
            page=c.page,
            topic=c.topic,
            relevance_score=c.relevance_score,
            snippet=c.content,
        )
        for c in response.citations
    ]

    escalation_out = EscalationOut(
        escalate=response.escalation.escalate if response.escalation else False,
        reason=response.escalation.reason if response.escalation else "",
        escalation_contact=response.escalation.escalation_contact if response.escalation else "",
        escalation_tier=response.escalation.escalation_tier if response.escalation else "",
        ticket_id=response.escalation.ticket_id if response.escalation else None,
    )

    return QueryResponse(
        query_id=response.query_id,
        session_id=response.session_id,
        answer=response.answer,
        citations=citations_out,
        confidence=response.confidence,
        escalation=escalation_out,
        hallucination_detected=response.hallucination.detected if response.hallucination else False,
        performance=PerformanceMetrics(
            retrieval_duration=response.performance.get("retrieval_duration", 0.0),
            llm_duration=response.performance.get("llm_duration", 0.0),
            total_duration=response.performance.get("total_duration", 0.0),
            cached=response.performance.get("cached", False)
        ),
        suggested_title=response.suggested_title,
        needs_clarification=response.needs_clarification,
        clarification_msg=response.clarification_msg,
        clarification_options=response.clarification_options
    )


# ── GET /api/health ───────────────────────────────────────────────

@router.get("/health", response_model=HealthResponse, summary="Health check")
async def health_endpoint() -> HealthResponse:
    settings = get_settings()

    # Check vector store
    vector_count = 0
    try:
        from backend.data.vectorstore import get_vector_store
        vector_count = get_vector_store().count()
    except Exception:
        vector_count = -1

    # Check tickets
    tickets_loaded = False
    try:
        tickets_path = Path(settings.tickets_csv_path)
        tickets_loaded = tickets_path.exists() and tickets_path.stat().st_size > 0
    except Exception:
        pass

    return HealthResponse(
        status="ok",
        version="1.0.0",
        vector_store_count=vector_count,
        tickets_loaded=tickets_loaded,
        llm_provider=settings.llm_provider,
        embedding_model=settings.embedding_model,
    )


# ── POST /api/feedback ────────────────────────────────────────────

@router.post("/feedback", response_model=FeedbackResponse, summary="Submit feedback on a response")
async def feedback_endpoint(
    req: FeedbackRequest,
    _api_key: str = Depends(verify_api_key),
) -> FeedbackResponse:
    """
    Records user feedback (1-5 rating + optional comment) for RLHF and
    offline evaluation. Currently logs to structured log; in production,
    persist to a feedback table.
    """
    feedback_id = str(uuid.uuid4())[:8]
    
    # Persist to local CSV for "Feedback Loop" demo
    feedback_file = Path("data/feedback_log.csv")
    feedback_file.parent.mkdir(parents=True, exist_ok=True)
    file_exists = feedback_file.exists()
    
    import csv
    with open(feedback_file, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["feedback_id", "query_id", "rating", "comment", "user_id"])
        writer.writerow([feedback_id, req.query_id, req.rating, req.comment, req.user_id])

    logger.info(
        "Feedback recorded | id=%s rating=%d",
        feedback_id, req.rating,
    )
    return FeedbackResponse(status="recorded", feedback_id=feedback_id)


# ── POST /api/ingest ──────────────────────────────────────────────

@router.post("/ingest", response_model=IngestResponse, summary="Trigger document ingestion")
async def ingest_endpoint(
    req: IngestRequest,
    _api_key: str = Depends(verify_api_key),
) -> IngestResponse:
    """
    Runs the full ingestion pipeline:
    parse → clean → chunk → embed → store in vector DB.
    """
    settings = get_settings()
    docs_path = Path(req.documents_path or settings.documents_path)
    start = time.time()
    errors: list[str] = []
    total_docs = 0
    total_chunks = 0

    try:
        from backend.data.chunking import get_chunker
        from backend.data.embeddings import get_embedding_service
        from backend.data.ingestion import ingest_directory
        from backend.data.vectorstore import get_vector_store

        store = get_vector_store()
        if req.reset_collection:
            store.reset()
            logger.info("Vector store reset before ingestion.")

        chunker = get_chunker()
        embedder = get_embedding_service()
        documents = ingest_directory(docs_path)
        total_docs = len(documents)

        for doc in documents:
            try:
                for page in doc.pages:
                    meta_base = {
                        "doc_id": doc.doc_id,
                        "source": doc.source_path,
                        "doc_type": doc.doc_type,
                        "topic": doc.topic,
                    }
                    chunks = chunker.split_text(
                        page.text,
                        metadata={**meta_base, "page": page.page_number},
                    )
                    if not chunks:
                        continue

                    contents = [c.content for c in chunks]
                    metas = [
                        {
                            **c.metadata,
                            "chunk_index": c.chunk_index,
                        }
                        for c in chunks
                    ]
                    embeddings = embedder.embed_batch(contents)
                    ids = [
                        f"{doc.doc_id}-p{page.page_number}-c{c.chunk_index}"
                        for c in chunks
                    ]
                    store.add_chunks(
                        contents=contents,
                        embeddings=embeddings,
                        metadatas=metas,
                        ids=ids,
                    )
                    total_chunks += len(chunks)
            except Exception as exc:
                err_msg = f"Error processing {doc.source_path}: {exc}"
                logger.error(err_msg)
                errors.append(err_msg)

    except Exception as exc:
        logger.exception("Ingestion pipeline failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ingestion error: {str(exc)}",
        )

    duration = round(time.time() - start, 2)
    status_str = "completed" if not errors else "completed_with_errors"

    logger.info(
        "Ingestion done: %d docs, %d chunks, %.1fs, %d errors",
        total_docs, total_chunks, duration, len(errors),
    )

    return IngestResponse(
        status=status_str,
        documents_processed=total_docs,
        chunks_added=total_chunks,
        errors=errors,
        duration_seconds=duration,
    )


# ── POST /api/upload ──────────────────────────────────────────────

from fastapi import UploadFile, File
import shutil

@router.post("/upload", summary="Upload and ingest a single file")
async def upload_endpoint(
    file: UploadFile = File(...),
    _api_key: str = Depends(verify_api_key),
) -> IngestResponse:
    """
    Accepts a single file, saves it to the documents directory,
    and triggers immediate ingestion for that file.
    """
    settings = get_settings()
    docs_path = Path(settings.documents_path)
    docs_path.mkdir(parents=True, exist_ok=True)
    
    file_path = docs_path / file.filename
    start = time.time()
    
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        from backend.data.chunking import get_chunker
        from backend.data.embeddings import get_embedding_service
        from backend.data.ingestion import parse_document
        from backend.data.vectorstore import get_vector_store

        doc = parse_document(file_path)
        if not doc:
            raise HTTPException(status_code=400, detail="Unsupported file format or empty file")

        store = get_vector_store()
        chunker = get_chunker()
        embedder = get_embedding_service()
        
        total_chunks = 0
        for page in doc.pages:
            meta_base = {
                "doc_id": doc.doc_id,
                "source": doc.source_path,
                "doc_type": doc.doc_type,
                "topic": doc.topic,
                "page": page.page_number
            }
            chunks = chunker.split_text(page.text, metadata=meta_base)
            if not chunks: continue
            
            contents = [c.content for c in chunks]
            metas = [{**c.metadata, "chunk_index": c.chunk_index} for c in chunks]
            embeddings = embedder.embed_batch(contents)
            ids = [f"{doc.doc_id}-p{page.page_number}-c{c.chunk_index}" for c in chunks]
            
            store.add_chunks(contents, embeddings, metas, ids)
            total_chunks += len(chunks)

        # Generate a summary
        from backend.agent.groq_direct import generate_groq_response
        summary_prompt = f"""You are a senior enterprise analyst. Generate a high-fidelity summary of "{doc.title}".
        
        ### SUMMARY STRUCTURE:
        1. **Executive BLUF**: A 2-sentence distillation of the document's core purpose.
        2. **Critical Takeaways**: 3-5 high-impact bullet points.
        3. **Identified Risks/Action Items**: List any explicit instructions or concerns found.
        
        DOCUMENT TEXT:
        {doc.full_text[:6000]}
        
        Use professional terminology and markdown headers. Omit all introductory fluff."""
        
        summary = generate_groq_response(summary_prompt)

        duration = round(time.time() - start, 2)
        return IngestResponse(
            status="completed",
            documents_processed=1,
            chunks_added=total_chunks,
            errors=[],
            duration_seconds=duration,
            summary=summary
        )
        
    except Exception as exc:
        logger.exception("Upload ingestion failed: %s", exc)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(exc)}")

