"""
tests/test_tools.py — Tests for document search, ticket search, and summarizer tools.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestDocumentSearch:
    def test_search_empty_store(self):
        from backend.tools.document_search import search_documents
        results = search_documents("test query", top_k=3)
        # Should return empty list, not error
        assert isinstance(results, list)

    def test_format_chunks_empty(self):
        from backend.tools.document_search import format_chunks_for_context
        result = format_chunks_for_context([])
        assert "No relevant" in result

    def test_format_chunks_with_data(self):
        from backend.data.vectorstore import RetrievedChunk
        from backend.tools.document_search import format_chunks_for_context

        chunks = [
            RetrievedChunk(
                chunk_id="c1", doc_id="doc1", content="Test content",
                source="test.pdf", page=1, topic="kubernetes",
                doc_type="pdf", relevance_score=0.95,
            ),
        ]
        result = format_chunks_for_context(chunks)
        assert "test.pdf" in result
        assert "kubernetes" in result


class TestTicketSearch:
    def test_search_missing_csv(self):
        from backend.tools.ticket_search import TicketSearchEngine
        engine = TicketSearchEngine(csv_path="nonexistent.csv")
        results = engine.search("test query")
        assert results == []

    def test_format_tickets_empty(self):
        from backend.tools.ticket_search import format_tickets_for_context
        result = format_tickets_for_context([])
        assert "No matching" in result

    def test_format_tickets_with_data(self):
        from backend.tools.ticket_search import TicketResult, format_tickets_for_context
        tickets = [
            TicketResult(
                ticket_id="TKT-001", title="Test ticket",
                description="Something broke", category="kubernetes",
                priority="high", status="resolved",
                resolution="Fixed it", created_at="2024-01-01",
                resolved_at="2024-01-02", relevance_score=0.8,
            ),
        ]
        result = format_tickets_for_context(tickets)
        assert "TKT-001" in result
        assert "Test ticket" in result


class TestSummarizer:
    def test_mock_summarize(self):
        from backend.tools.summarizer import summarize
        result = summarize("What is Docker?", "Docker is a containerization platform.")
        assert isinstance(result, str)
        assert len(result) > 0
        # Mock mode should include "[Mock Summary]"
        assert "Mock Summary" in result or "Docker" in result.lower()
