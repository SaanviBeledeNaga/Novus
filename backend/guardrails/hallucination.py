"""
backend/guardrails/hallucination.py — Hallucination detection.

Checks whether the LLM-generated answer fabricates citation IDs that were
not present in the retrieved chunks. Also flags implausibly long or
confident-sounding answers with zero retrieved context.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class HallucinationResult:
    detected: bool
    fabricated_citations: list[str]
    reason: str
    confidence_penalty: float   # Amount to subtract from confidence score


# Pattern that matches [[doc_id:chunk_id]] style citations
_CITATION_RE = re.compile(r"\[\[([^\]]+)\]\]")


def check_hallucination(
    answer: str,
    retrieved_chunk_ids: list[str],
    context: str,
) -> HallucinationResult:
    """
    Detect potential hallucination in the LLM answer.

    Checks:
    1. Citation fabrication: answer cites IDs not in the retrieved set.
    2. Empty context: LLM produced a confident answer despite no retrieval.

    Args:
        answer:               The LLM-generated answer text.
        retrieved_chunk_ids:  The chunk_ids returned by vector search.
        context:              The assembled context passed to the LLM.

    Returns:
        HallucinationResult with detected flag and penalty.
    """
    # ── Check 1: Citation fabrication ─────────────────────────────
    cited_ids = _CITATION_RE.findall(answer)
    fabricated = [cid for cid in cited_ids if cid not in retrieved_chunk_ids]

    if fabricated:
        return HallucinationResult(
            detected=True,
            fabricated_citations=fabricated,
            reason=f"Answer references {len(fabricated)} citation(s) not found in retrieved context: {fabricated}",
            confidence_penalty=0.25,
        )

    # ── Check 2: Confident answer with empty context ────────────────
    if not context.strip() and len(answer.strip()) > 100:
        return HallucinationResult(
            detected=True,
            fabricated_citations=[],
            reason="LLM generated a detailed answer despite no retrieved context.",
            confidence_penalty=0.30,
        )

    # ── Check 3: Answer is suspiciously long vs context ────────────
    if context and len(answer) > len(context) * 2:
        return HallucinationResult(
            detected=True,
            fabricated_citations=[],
            reason="Answer is significantly longer than retrieved context — possible hallucination.",
            confidence_penalty=0.15,
        )

    return HallucinationResult(
        detected=False,
        fabricated_citations=[],
        reason="No hallucination detected.",
        confidence_penalty=0.0,
    )
