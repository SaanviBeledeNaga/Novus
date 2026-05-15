"""
backend/tools/document_search.py — Document Search Tool.

Embeds the query using SentenceTransformers, retrieves the Top-K most
similar chunks from ChromaDB, optionally reranks them with a cross-encoder,
and returns results with full metadata for citation.
"""
from __future__ import annotations

import logging
from pathlib import Path
from dataclasses import asdict

from backend.config import get_settings
from backend.data.embeddings import get_embedding_service
from backend.data.vectorstore import RetrievedChunk, get_vector_store

logger = logging.getLogger(__name__)


def search_documents(query: str, top_k: int | None = None) -> list[RetrievedChunk]:
    """
    Vector-similarity document search.

    Args:
        query:  The natural-language query string.
        top_k:  Number of chunks to return (defaults to settings.top_k).

    Returns:
        List of RetrievedChunk objects sorted by relevance (highest first).
    """
    settings = get_settings()
    k = top_k or settings.top_k

    # 1. Embed query
    embedding_svc = get_embedding_service()
    query_vector = embedding_svc.embed_text(query)

    # 2. Vector search
    store = get_vector_store()
    if store.count == 0:
        logger.warning("Vector store is empty — no documents ingested yet.")
        return []

    chunks = store.query(query_embedding=query_vector, top_k=k)
    logger.info("Retrieved %d chunks for query: '%s'", len(chunks), query[:60])

    # 3. Optional cross-encoder reranking
    if settings.use_reranker and chunks:
        chunks = _rerank(query, chunks, settings.reranker_model)

    return chunks


def _rerank(query: str, chunks: list[RetrievedChunk], model_name: str) -> list[RetrievedChunk]:
    """Rerank chunks using a cross-encoder model."""
    try:
        from sentence_transformers import CrossEncoder

        model = CrossEncoder(model_name)
        pairs = [(query, c.content) for c in chunks]
        scores = model.predict(pairs)

        # Attach reranker scores and sort
        for chunk, score in zip(chunks, scores):
            chunk.relevance_score = float(score)

        chunks.sort(key=lambda c: c.relevance_score, reverse=True)
        logger.info("Reranked %d chunks with cross-encoder '%s'", len(chunks), model_name)
    except ImportError:
        logger.warning("CrossEncoder not available — skipping reranking.")
    except Exception as exc:
        logger.error("Reranking failed: %s", exc)

    return chunks


def format_chunks_for_context(chunks: list[RetrievedChunk]) -> str:
    """
    Format retrieved chunks as a numbered context block for the LLM prompt.
    Each entry includes the source citation marker.
    """
    if not chunks:
        return "No relevant documents found."

    lines: list[str] = []
    for i, chunk in enumerate(chunks, 1):
        # Extract a clean name from the source path (filename without extension)
        source_name = Path(chunk.source).stem.replace(" ", "-").upper()
        topic_slug = chunk.topic.replace(" ", "-").upper() or "TECH"
        
        # Combine into a professional but unique ID
        clean_id = f"KB-{topic_slug}-{source_name}"
        chunk.doc_id = clean_id # Update the chunk object so it's consistent in frontend
        
        lines.append(
            f"[{i}] Source: {clean_id}\n"
            f"{chunk.content}\n"
        )
    return "\n---\n".join(lines)
