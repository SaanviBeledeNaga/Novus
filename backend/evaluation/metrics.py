"""
backend/evaluation/metrics.py — Retrieval evaluation metrics.

Implements:
  - Precision@K
  - Recall@K
  - Mean Reciprocal Rank (MRR)
  - Evaluation harness for batch Q&A pairs
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class EvalSample:
    query: str
    relevant_doc_ids: list[str]     # Ground-truth relevant document IDs


@dataclass
class EvalResult:
    query: str
    retrieved_ids: list[str]
    relevant_ids: list[str]
    precision_at_k: float
    recall_at_k: float
    f1_score_at_k: float
    reciprocal_rank: float


def precision_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    top_k = retrieved[:k]
    hits = sum(1 for r in top_k if r in relevant)
    return hits / k if k > 0 else 0.0


def recall_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    top_k = retrieved[:k]
    hits = sum(1 for r in top_k if r in relevant)
    return hits / len(relevant) if relevant else 0.0


def f1_score_at_k(precision: float, recall: float) -> float:
    if (precision + recall) == 0:
        return 0.0
    return 2 * (precision * recall) / (precision + recall)


def reciprocal_rank(retrieved: list[str], relevant: set[str]) -> float:
    for rank, doc_id in enumerate(retrieved, start=1):
        if doc_id in relevant:
            return 1.0 / rank
    return 0.0


def mean_reciprocal_rank(results: list[EvalResult]) -> float:
    if not results:
        return 0.0
    return sum(r.reciprocal_rank for r in results) / len(results)


def evaluate_retrieval(
    samples: list[EvalSample],
    k: int = 5,
) -> dict:
    """
    Run retrieval evaluation over a list of labeled samples.

    Args:
        samples: List of EvalSample with query and ground-truth relevant_doc_ids.
        k:       Top-K cutoff for Precision and Recall.

    Returns:
        Dict with per-query results and aggregate metrics.
    """
    from backend.tools.document_search import search_documents

    results: list[EvalResult] = []

    for sample in samples:
        chunks = search_documents(sample.query, top_k=k)
        retrieved_ids = [c.doc_id for c in chunks]
        relevant_set = set(sample.relevant_doc_ids)

        p = precision_at_k(retrieved_ids, relevant_set, k)
        r = recall_at_k(retrieved_ids, relevant_set, k)
        f1 = f1_score_at_k(p, r)

        result = EvalResult(
            query=sample.query,
            retrieved_ids=retrieved_ids,
            relevant_ids=sample.relevant_doc_ids,
            precision_at_k=p,
            recall_at_k=r,
            f1_score_at_k=f1,
            reciprocal_rank=reciprocal_rank(retrieved_ids, relevant_set),
        )
        results.append(result)
        logger.info(
            "Query: '%s' | P@%d=%.2f | R@%d=%.2f | RR=%.2f",
            sample.query[:50], k, result.precision_at_k,
            k, result.recall_at_k, result.reciprocal_rank,
        )

    mrr = mean_reciprocal_rank(results)
    avg_precision = sum(r.precision_at_k for r in results) / len(results) if results else 0.0
    avg_recall = sum(r.recall_at_k for r in results) / len(results) if results else 0.0
    avg_f1 = sum(r.f1_score_at_k for r in results) / len(results) if results else 0.0

    aggregate = {
        "k": k,
        "num_queries": len(results),
        f"avg_precision@{k}": round(avg_precision, 4),
        f"avg_recall@{k}": round(avg_recall, 4),
        f"avg_f1@{k}": round(avg_f1, 4),
        "mrr": round(mrr, 4),
        "per_query": [
            {
                "query": r.query,
                f"precision@{k}": r.precision_at_k,
                f"recall@{k}": r.recall_at_k,
                f"f1@{k}": r.f1_score_at_k,
                "rr": r.reciprocal_rank,
            }
            for r in results
        ],
    }
    return aggregate
