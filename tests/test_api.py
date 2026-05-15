"""
tests/test_api.py — Tests for FastAPI endpoints.
"""
import sys
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.main import app
from backend.config import get_settings


API_KEY = get_settings().api_secret_key
HEADERS = {"X-API-Key": API_KEY}


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_root():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/")
    assert resp.status_code == 200
    body = resp.json()
    assert "message" in body
    assert "Knowledge Copilot" in body["message"]


@pytest.mark.anyio
async def test_health():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "vector_store_count" in body
    assert "embedding_model" in body


@pytest.mark.anyio
async def test_query_no_auth():
    """Query without API key should return 401."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/api/query", json={"query": "test"})
    assert resp.status_code == 401


@pytest.mark.anyio
async def test_query_with_auth():
    """Query with valid API key should return 200 and proper structure."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/query",
            json={"query": "How do I restart a Kubernetes pod?", "session_id": "test-session"},
            headers=HEADERS,
        )
    assert resp.status_code == 200
    body = resp.json()
    assert "answer" in body
    assert "citations" in body
    assert "confidence" in body
    assert "escalation" in body
    assert "query_id" in body
    assert "session_id" in body
    assert isinstance(body["confidence"], (int, float))
    assert isinstance(body["citations"], list)


@pytest.mark.anyio
async def test_query_empty_string():
    """Empty query should return 422 validation error."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/query",
            json={"query": ""},
            headers=HEADERS,
        )
    assert resp.status_code == 422


@pytest.mark.anyio
async def test_feedback():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/feedback",
            json={"query_id": "test-q1", "rating": 5, "comment": "Great!"},
            headers=HEADERS,
        )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "recorded"
    assert "feedback_id" in body


@pytest.mark.anyio
async def test_feedback_invalid_rating():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/feedback",
            json={"query_id": "test-q1", "rating": 10},
            headers=HEADERS,
        )
    assert resp.status_code == 422
