"""
backend/guardrails/confidence.py — Confidence scoring for RAG responses.

Computes a 0.0–1.0 confidence score based on:
  1. Average retrieval relevance score from vector search
  2. Answer–context token overlap (grounding ratio)
"""
from __future__ import annotations

import re


def compute_confidence(
    answer: str,
    retrieved_scores: list[float],
    context: str,
    retrieval_weight: float = 0.6,
    overlap_weight: float = 0.4,
) -> float:
    """
    Compute a composite confidence score.

    Args:
        answer:            The LLM-generated answer text.
        retrieved_scores:  List of relevance scores from vector retrieval (0–1).
        context:           The full retrieved context passed to the LLM.
        retrieval_weight:  Weight for the retrieval score component.
        overlap_weight:    Weight for the answer-context overlap component.

    Returns:
        Float in [0.0, 1.0].
    """
    retrieval_score = _avg_retrieval_score(retrieved_scores)
    overlap_score = _answer_context_overlap(answer, context)
    confidence = (retrieval_weight * retrieval_score) + (overlap_weight * overlap_score)
    return round(min(max(confidence, 0.0), 1.0), 4)


def _avg_retrieval_score(scores: list[float]) -> float:
    """Average of retrieval relevance scores, or 0 if empty."""
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


def _answer_context_overlap(answer: str, context: str) -> float:
    """
    Compute the fraction of answer tokens that also appear in the context.
    This is a lightweight proxy for answer grounding / faithfulness.
    """
    answer_tokens = _tokenize(answer)
    context_tokens = set(_tokenize(context))

    if not answer_tokens:
        return 0.0

    matched = sum(1 for t in answer_tokens if t in context_tokens)
    return matched / len(answer_tokens)


def _tokenize(text: str) -> list[str]:
    """Simple lowercase word tokenizer that filters stop-words and short tokens."""
    _STOP = {
        "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "can", "to", "of", "in", "for", "on", "with",
        "at", "by", "from", "as", "into", "through", "this", "that", "these",
        "those", "it", "its", "and", "or", "but", "not", "no", "so", "if",
        "then", "than", "when", "where", "which", "who", "what", "how",
    }
    text = text.lower()
    tokens = re.findall(r"\b[a-z][a-z0-9_-]{2,}\b", text)
    return [t for t in tokens if t not in _STOP]
