"""
backend/guardrails/escalation.py — Escalation logic.

Decides whether a query+answer pair should be escalated to a human expert
based on confidence score, hallucination detection, and other signals.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EscalationDecision:
    escalate: bool
    reason: str
    escalation_contact: str
    escalation_tier: str    # "L1" | "L2" | "L3"
    ticket_id: str | None = None


def decide_escalation(
    confidence: float,
    hallucination_detected: bool,
    retrieved_count: int,
    query: str,
    escalation_contact: str,
    threshold: float = 0.65,
) -> EscalationDecision:
    """
    Determine whether to escalate to a human expert.

    Escalation triggers (any one is sufficient):
      - Confidence below threshold
      - Hallucination detected
      - Zero documents retrieved

    Args:
        confidence:             Computed confidence score (0–1).
        hallucination_detected: Whether hallucination was flagged.
        retrieved_count:        Number of chunks retrieved.
        query:                  Original user query (used for tier inference).
        escalation_contact:     Email or channel for human escalation.
        threshold:              Minimum acceptable confidence.

    Returns:
        EscalationDecision dataclass.
    """
    reasons: list[str] = []

    if confidence < threshold:
        reasons.append(f"Low confidence ({confidence:.2f} < {threshold})")

    if hallucination_detected:
        reasons.append("Potential hallucination detected in answer")

    if retrieved_count == 0:
        reasons.append("No relevant documents or tickets found")

    if not reasons:
        return EscalationDecision(
            escalate=False,
            reason="Response meets quality threshold.",
            escalation_contact="",
            escalation_tier="",
        )

    tier = _infer_tier(confidence, hallucination_detected, retrieved_count)

    return EscalationDecision(
        escalate=True,
        reason="; ".join(reasons),
        escalation_contact=escalation_contact,
        escalation_tier=tier,
    )


def _infer_tier(confidence: float, hallucination: bool, retrieved_count: int) -> str:
    """
    Infer escalation severity tier.
      L1 — Minor: slightly low confidence, route to helpdesk.
      L2 — Moderate: hallucination or zero retrieval, route to subject expert.
      L3 — Severe: both hallucination and zero retrieval, route to senior team.
    """
    if hallucination and retrieved_count == 0:
        return "L3"
    if hallucination or retrieved_count == 0:
        return "L2"
    return "L1"
