"""
backend/api/schemas.py — Pydantic request/response models for all API endpoints.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator


# ── Request models ────────────────────────────────────────────────

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000, description="User's natural-language question")
    session_id: str = Field(default="default", description="Session ID for conversation continuity")
    user_id: str = Field(default="anonymous", description="User identifier for audit logging")
    top_k: int | None = Field(default=None, ge=1, le=20, description="Override default Top-K retrieval count")
    web_search: bool = Field(default=False, description="Enable global knowledge bypass")

    @field_validator("query")
    @classmethod
    def strip_query(cls, v: str) -> str:
        return v.strip()


class FeedbackRequest(BaseModel):
    query_id: str = Field(..., description="ID of the query being rated")
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 (poor) to 5 (excellent)")
    comment: str | None = Field(default=None, max_length=1000)
    user_id: str = Field(default="anonymous")


class IngestRequest(BaseModel):
    documents_path: str | None = Field(default=None, description="Override documents directory path")
    reset_collection: bool = Field(default=False, description="Clear existing vectors before ingesting")


# ── Response models ───────────────────────────────────────────────

class CitationOut(BaseModel):
    chunk_id: str
    doc_id: str
    source: str
    page: int
    topic: str
    relevance_score: float = Field(..., ge=0.0, le=1.0)
    snippet: str


class EscalationOut(BaseModel):
    escalate: bool
    reason: str
    escalation_contact: str
    escalation_tier: str
    ticket_id: str | None = None


class PerformanceMetrics(BaseModel):
    retrieval_duration: float
    llm_duration: float
    total_duration: float
    cached: bool = False

class QueryResponse(BaseModel):
    query_id: str
    session_id: str
    answer: str
    citations: list[CitationOut]
    confidence: float = Field(..., ge=0.0, le=1.0)
    escalation: EscalationOut
    hallucination_detected: bool
    performance: PerformanceMetrics
    suggested_title: str | None = None
    needs_clarification: bool = False
    clarification_msg: str | None = None
    clarification_options: list[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "1.0.0"
    vector_store_count: int
    tickets_loaded: bool
    llm_provider: str
    embedding_model: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class FeedbackResponse(BaseModel):
    status: str = "recorded"
    feedback_id: str


class IngestResponse(BaseModel):
    status: str
    documents_processed: int
    chunks_added: int
    errors: list[str] = Field(default_factory=list)
    duration_seconds: float
    summary: str | None = None
