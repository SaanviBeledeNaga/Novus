"""
backend/tools/ticket_search.py — IT Support Ticket Search Tool.

Loads the tickets CSV into a Pandas DataFrame (cached in memory) and
performs keyword + relevance scoring search against title, description,
category and resolution fields.
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class TicketResult:
    ticket_id: str
    issue_summary: str
    detailed_description: str
    category: str
    priority: str
    status: str
    resolution: str
    root_cause: str = ""
    fix_type: str = ""
    difficulty: str = "medium"
    ambiguity: str = "low"
    related_tickets: str = ""
    created_at: str = ""
    relevance_score: float = 0.0


class TicketSearchEngine:
    """In-memory keyword search over IT support tickets CSV."""

    SEARCH_FIELDS = ["issue_summary", "detailed_description", "category", "resolution", "root_cause"]

    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self._df: pd.DataFrame | None = None

    @property
    def updates_df(self) -> pd.DataFrame:
        if self._updates_df is None:
            path = Path(self.updates_path)
            if path.exists():
                self._updates_df = pd.read_csv(path, dtype=str)
            else:
                self._updates_df = pd.DataFrame()
        return self._updates_df

    @property
    def df(self) -> pd.DataFrame:
        if self._df is None:
            path = Path(self.csv_path)
            if not path.exists():
                logger.warning("Tickets CSV not found at %s", path)
                self._df = pd.DataFrame()
            else:
                self._df = pd.read_csv(path, dtype=str, keep_default_na=False)
                self._df.fillna("", inplace=True)
        return self._df

    def search(self, query: str, top_k: int = 5) -> list[TicketResult]:
        """
        Score each ticket by keyword overlap with the query.
        Returns top_k results sorted by relevance score.
        """
        if self.df.empty:
            return []

        tokens = _tokenise(query)
        scores: list[float] = []

        for _, row in self.df.iterrows():
            combined = " ".join(
                str(row.get(f, "")) for f in self.SEARCH_FIELDS
            ).lower()
            score = _overlap_score(tokens, combined)
            scores.append(score)

        self.df["_score"] = scores
        top = self.df[self.df["_score"] > 0].nlargest(top_k, "_score")

        results: list[TicketResult] = []
        for _, row in top.iterrows():
            results.append(
                TicketResult(
                    ticket_id=row.get("ticket_id", ""),
                    issue_summary=row.get("issue_summary", ""),
                    detailed_description=row.get("detailed_description", ""),
                    category=row.get("category", ""),
                    priority=row.get("priority", ""),
                    status=row.get("status", ""),
                    resolution=row.get("resolution", ""),
                    root_cause=row.get("root_cause", ""),
                    fix_type=row.get("fix_type", ""),
                    difficulty=row.get("difficulty", "medium"),
                    ambiguity=row.get("ambiguity", "low"),
                    related_tickets=row.get("related_tickets", ""),
                    created_at=row.get("created_at", ""),
                    relevance_score=float(row["_score"]),
                )
            )

        self.df.drop(columns=["_score"], inplace=True)
        return results


def _tokenise(text: str) -> list[str]:
    """Lowercase, strip punctuation, split into tokens."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return [t for t in text.split() if len(t) >= 2]


def _overlap_score(query_tokens: list[str], target: str) -> float:
    """Simple token overlap score normalised by query length."""
    if not query_tokens:
        return 0.0
    matched = sum(1 for t in query_tokens if t in target)
    return matched / len(query_tokens)


def format_tickets_for_context(tickets: list[TicketResult]) -> str:
    if not tickets:
        return "No matching historical IT tickets found."

    lines: list[str] = []
    for i, t in enumerate(tickets, 1):
        lines.append(
            f"[Ticket {i}] ID: {t.ticket_id} | {t.issue_summary}\n"
            f"  Category: {t.category} | Priority: {t.priority} | Status: {t.status}\n"
            f"  Description: {t.detailed_description}\n"
            f"  Root Cause: {t.root_cause} | Fix Type: {t.fix_type}\n"
            f"  Resolution: {t.resolution}\n"
            f"  Related Incidents: {t.related_tickets}"
        )
    return "\n\n".join(lines)


@lru_cache(maxsize=1)
def get_ticket_engine() -> TicketSearchEngine:
    from backend.config import get_settings
    return TicketSearchEngine(csv_path=get_settings().tickets_csv_path)


def search_tickets(query: str, top_k: int = 5) -> list[TicketResult]:
    """Convenience function: search the ticket engine."""
    return get_ticket_engine().search(query, top_k=top_k)
