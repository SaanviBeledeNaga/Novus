"""
tests/test_guardrails.py — Tests for confidence, hallucination, and escalation.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestConfidence:
    def test_compute_high_confidence(self):
        from backend.guardrails.confidence import compute_confidence
        score = compute_confidence(
            answer="Kubernetes pods can be restarted using kubectl delete pod.",
            retrieved_scores=[0.92, 0.88, 0.85],
            context="Kubernetes pods can be restarted using kubectl delete pod command in namespace.",
        )
        assert 0.0 <= score <= 1.0
        assert score > 0.5  # High retrieval + high overlap

    def test_compute_zero_retrieval(self):
        from backend.guardrails.confidence import compute_confidence
        score = compute_confidence(
            answer="Some answer",
            retrieved_scores=[],
            context="",
        )
        assert score == 0.0

    def test_compute_low_overlap(self):
        from backend.guardrails.confidence import compute_confidence
        score = compute_confidence(
            answer="This answer has completely unrelated content about bananas and oranges.",
            retrieved_scores=[0.9, 0.85],
            context="Kubernetes pod restart kubectl delete deployment namespace.",
        )
        # Should be moderate — good retrieval but low overlap
        assert 0.0 <= score <= 1.0


class TestHallucination:
    def test_no_hallucination(self):
        from backend.guardrails.hallucination import check_hallucination
        result = check_hallucination(
            answer="The answer is 42 [[doc1:chunk1]].",
            retrieved_chunk_ids=["doc1:chunk1"],
            context="The answer is 42.",
        )
        assert result.detected is False
        assert result.confidence_penalty == 0.0

    def test_fabricated_citation(self):
        from backend.guardrails.hallucination import check_hallucination
        result = check_hallucination(
            answer="Based on [[fake-doc:fake-chunk]], the answer is...",
            retrieved_chunk_ids=["real-doc:real-chunk"],
            context="Some context.",
        )
        assert result.detected is True
        assert "fake-doc:fake-chunk" in result.fabricated_citations
        assert result.confidence_penalty > 0

    def test_confident_with_no_context(self):
        from backend.guardrails.hallucination import check_hallucination
        long_answer = "x " * 100  # >100 chars
        result = check_hallucination(
            answer=long_answer,
            retrieved_chunk_ids=[],
            context="",
        )
        assert result.detected is True
        assert result.confidence_penalty > 0


class TestEscalation:
    def test_no_escalation(self):
        from backend.guardrails.escalation import decide_escalation
        decision = decide_escalation(
            confidence=0.85,
            hallucination_detected=False,
            retrieved_count=5,
            query="How to restart a pod?",
            escalation_contact="support@co.com",
        )
        assert decision.escalate is False

    def test_low_confidence_escalation(self):
        from backend.guardrails.escalation import decide_escalation
        decision = decide_escalation(
            confidence=0.40,
            hallucination_detected=False,
            retrieved_count=2,
            query="Complex question",
            escalation_contact="support@co.com",
        )
        assert decision.escalate is True
        assert "Low confidence" in decision.reason
        assert decision.escalation_tier == "L1"

    def test_hallucination_escalation(self):
        from backend.guardrails.escalation import decide_escalation
        decision = decide_escalation(
            confidence=0.70,
            hallucination_detected=True,
            retrieved_count=3,
            query="Some query",
            escalation_contact="support@co.com",
        )
        assert decision.escalate is True
        assert decision.escalation_tier == "L2"

    def test_severe_escalation(self):
        from backend.guardrails.escalation import decide_escalation
        decision = decide_escalation(
            confidence=0.20,
            hallucination_detected=True,
            retrieved_count=0,
            query="Unknown topic",
            escalation_contact="support@co.com",
        )
        assert decision.escalate is True
        assert decision.escalation_tier == "L3"
