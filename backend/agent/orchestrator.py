"""
backend/agent/orchestrator.py — High-performance Agent Orchestrator.
Refactored for absolute stability and sub-second reasoning.
"""
import logging
import asyncio
import time
import uuid
import json
import re
from dataclasses import dataclass, field
from backend.config import get_settings
from backend.tools.document_search import search_documents
from backend.tools.summarizer import summarize
from backend.guardrails.hallucination import check_hallucination, HallucinationResult
from backend.guardrails.escalation import decide_escalation, EscalationDecision
from backend.agent.groq_direct import generate_groq_response
from backend.tools.document_search import format_chunks_for_context
from backend.data.tickets import search_tickets
from backend.tools.reranker import get_reranker

logger = logging.getLogger(__name__)

@dataclass
class AgentResponse:
    answer: str
    thought: str = ""
    steps: list[str] = field(default_factory=list)
    citations: list = field(default_factory=list)
    confidence: float = 0.0
    escalation: EscalationDecision | None = None
    hallucination: HallucinationResult | None = None
    query_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    performance: dict = field(default_factory=dict)
    session_id: str = ""
    suggested_title: str | None = None
    needs_clarification: bool = False
    clarification_msg: str | None = None
    clarification_options: list[str] = field(default_factory=list)

SYSTEM_PROMPT = """You are Novus, the Enterprise Intelligence Assistant. 
Your goal is to provide expert-level, comprehensive IT support and documentation retrieval.

### GROUNDEDNESS RULES:
1. **No Hallucinations**: Every fact MUST be directly supported by the retrieved Knowledge (KB) or Tickets.
2. **Specific Matching**: If the retrieved documents do not mention the SPECIFIC issue (e.g., if the user asks about DNS but you only have VPN docs), do NOT try to adapt the solution. 
3. **Escalation Protocol**: If no specific solution is found in the context, state: "I could not find a specific resolution for this issue in our database." Then, provide a general brief of what the issue is and pivot to the **Human Escalation protocol** immediately.
4. **ID Integrity**: Only provide [Doc ID] or [Ticket ID] if they are found in the provided context and are RELEVANT to the query. Never invent IDs.
5. **Deduplication**: The source document name displayed MUST always be identical to the Document ID.

If the query is general knowledge (e.g., baking), answer directly without citations.
If the solution is missing, activate the **Human Escalation protocol** in your response. """

class AgentOrchestrator:
    def __init__(self):
        self.settings = get_settings()
        self.memory_store = {}

    def _parse_thought(self, raw: str) -> dict:
        try:
            match = re.search(r'\{.*\}', raw, re.DOTALL)
            if match:
                return json.loads(match.group())
        except:
            pass
        return {"thought": "Analyzing request...", "search_docs": True, "lookup_tickets": True}

    def _generate_suggested_title(self, query: str, answer: str) -> str:
        prompt = [
            {"role": "system", "content": "You are a titling assistant. Given a query, generate a concise, 3-word title summarizing the topic. ONLY output the title, nothing else."},
            {"role": "user", "content": f"Query: {query}\n\nTitle:"}
        ]
        try:
            return generate_groq_response(prompt, model="llama-3.1-8b-instant").strip('"').strip('.')
        except:
            return "New Chat"

    async def run(self, query: str, session_id: str = "default", web_search: bool = False) -> AgentResponse:
        start_total = time.time()
        logger.info(f"--- AGENT START | {query[:40]} ---")
        
        if session_id not in self.memory_store:
            self.memory_store[session_id] = []
        
        history = self.memory_store[session_id][-4:] # Last 2 turns

        try:
            # 1. FAST PLANNING
            plan_msgs = history + [{"role": "user", "content": f"QUERY: {query}\n\nTask: Decide if this needs doc search. For general knowledge or non-enterprise queries (like baking, travel, hobbies), set both search_docs and lookup_tickets to false. Return JSON: {{'thought': '...', 'search_docs': bool, 'lookup_tickets': bool}}"}]
            raw_thought = await asyncio.to_thread(generate_groq_response, plan_msgs, model="llama-3.1-8b-instant")
            plan = self._parse_thought(raw_thought)
            
            steps = []
            doc_chunks = []
            ticket_results = []

            # 2. RETRIEVAL (Parallelized)
            start_ret = time.time()
            tasks = []
            
            async def dummy_task(): return []
            
            if plan.get("search_docs"):
                steps.append("Searching documents...")
                async def doc_task():
                    raw = await asyncio.to_thread(search_documents, query, top_k=5)
                    if len(raw) > 3:
                        return await asyncio.to_thread(get_reranker().rerank, query, raw, top_n=3)
                    return raw[:3]
                tasks.append(doc_task())
            else:
                tasks.append(dummy_task())

            if plan.get("lookup_tickets"):
                steps.append("Checking IT tickets...")
                tasks.append(asyncio.to_thread(search_tickets, query))
            else:
                tasks.append(dummy_task())

            # Execute in parallel
            results = await asyncio.gather(*tasks)
            doc_chunks = results[0] if isinstance(results[0], list) else []
            ticket_results = results[1] if isinstance(results[1], list) else []
            
            ret_dur = time.time() - start_ret

            # 3. SYNTHESIS
            steps.append("Synthesizing answer...")
            context = format_chunks_for_context(doc_chunks)
            # Deduplicate tickets
            ticket_results = list(dict.fromkeys(ticket_results))
            tickets_context = "\n".join(ticket_results)
            
            final_prompt = history + [
                {"role": "system", "content": f"{SYSTEM_PROMPT}\n\nRetrieved Knowledge (KB):\n{context}\n\nPast IT Tickets:\n{tickets_context}"},
                {"role": "user", "content": query}
            ]
            
            start_llm = time.time()
            # Performance tweak: Use a faster model if no context found to avoid waiting for 70b
            synthesis_model = "llama-3.1-8b-instant" if (len(doc_chunks) + len(ticket_results)) == 0 else None
            answer = await asyncio.to_thread(generate_groq_response, final_prompt, model=synthesis_model) 
            llm_dur = time.time() - start_llm

            # 4. FAST GUARDRAILS
            # Dynamic confidence calculation
            retrieved_total = len(doc_chunks) + len(ticket_results)
            
            # Check if retrieved results are high-quality
            max_score = max([c.relevance_score for c in doc_chunks]) if doc_chunks else 0.0
            
            if retrieved_total == 0 or max_score < 0.4:
                confidence = 0.1
            elif retrieved_total < 2:
                confidence = 0.5
            else:
                avg_score = sum(c.relevance_score for c in doc_chunks) / len(doc_chunks) if doc_chunks else 0.8
                confidence = round(min(0.95, avg_score + 0.1), 2)

            # FORCE ESCALATION if the AI explicitly says it didn't find the answer
            ai_says_not_found = any(phrase in answer.lower() for phrase in ["could not find", "no specific resolution", "not found in our database", "escalat"])
            if ai_says_not_found:
                confidence = 0.1 # This will trigger the escalation banner
            
            chunk_ids = [c.chunk_id for c in doc_chunks]
            hallucination = check_hallucination(answer, chunk_ids, context)
            
            # Decide escalation
            is_technical = plan.get("search_docs") or plan.get("lookup_tickets") or retrieved_total > 0
            
            escalation = decide_escalation(
                confidence=confidence,
                hallucination_detected=hallucination.detected,
                retrieved_count=retrieved_total,
                query=query,
                escalation_contact=self.settings.escalation_email
            )
            
            if not is_technical:
                escalation.escalate = False
            
            # If AI explicitly asked to escalate, make sure the button is there
            if ai_says_not_found and is_technical:
                escalation.escalate = True
                escalation.reason = "AI suggested human escalation due to information gap."

            
            title = None
            if len(history) == 0:
                title = self._generate_suggested_title(query, answer)

            # Cleanup
            from backend.guardrails.privacy import redact_pii
            answer = redact_pii(answer)
            self.memory_store[session_id].append({"role": "user", "content": query})
            self.memory_store[session_id].append({"role": "assistant", "content": answer})

            perf = {
                "retrieval_duration": round(ret_dur, 3),
                "llm_duration": round(llm_dur, 3),
                "total_duration": round(time.time() - start_total, 3)
            }

            # Deduplicate citations by doc_id
            unique_citations = []
            seen_ids = set()
            for chunk in doc_chunks:
                if chunk.doc_id not in seen_ids:
                    unique_citations.append(chunk)
                    seen_ids.add(chunk.doc_id)
            
            # Extract ticket mentions and add to citations
            from backend.data.vectorstore import RetrievedChunk
            ticket_mentions = re.findall(r'IT-(\d+)', answer)
            for t_num in set(ticket_mentions):
                kb_id = f"KB-{t_num}"
                if kb_id not in seen_ids:
                    unique_citations.append(RetrievedChunk(
                        chunk_id=f"IT-{t_num}", doc_id=kb_id, content="", source=f"Ticket IT-{t_num}",
                        page=0, topic="IT Support", doc_type="ticket", relevance_score=1.0
                    ))
                    seen_ids.add(kb_id)

            return AgentResponse(
                answer=answer, thought=plan.get("thought", ""), steps=steps,
                citations=unique_citations, confidence=confidence,
                escalation=escalation, hallucination=hallucination,
                performance=perf, session_id=session_id, suggested_title=title
            )

        except Exception as e:
            logger.error(f"Agent error: {e}")
            return AgentResponse(answer=f"I encountered an error processing your request: {str(e)}", session_id=session_id)

_agent = AgentOrchestrator()
def get_agent():
    return _agent
