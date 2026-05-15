"""
scripts/evaluate.py — Run retrieval evaluation metrics against test queries.

Usage: python scripts/evaluate.py
"""
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

# Evaluation queries with ground-truth relevant document IDs
EVAL_SAMPLES = [
    {
        "query": "How do I restart a Kubernetes pod?",
        "relevant_doc_ids": ["kubernetes_operations"],
    },
    {
        "query": "Docker build multi-stage production",
        "relevant_doc_ids": ["docker_guide"],
    },
    {
        "query": "FastAPI dependency injection example",
        "relevant_doc_ids": ["fastapi_best_practices"],
    },
    {
        "query": "Python logging best practices",
        "relevant_doc_ids": ["python_sop"],
    },
    {
        "query": "Kafka consumer group lag fix",
        "relevant_doc_ids": ["kafka_guide"],
    },
    {
        "query": "Kubernetes OOMKilled memory limit",
        "relevant_doc_ids": ["kubernetes_operations"],
    },
    {
        "query": "Docker compose services",
        "relevant_doc_ids": ["docker_guide"],
    },
    {
        "query": "FastAPI background tasks",
        "relevant_doc_ids": ["fastapi_best_practices"],
    },
    {
        "query": "Python virtual environment setup",
        "relevant_doc_ids": ["python_sop"],
    },
    {
        "query": "Kafka producer example Python",
        "relevant_doc_ids": ["kafka_guide"],
    },
]


def main():
    from backend.data.vectorstore import get_vector_store
    from backend.evaluation.metrics import EvalSample, evaluate_retrieval

    store = get_vector_store()
    if store.count == 0:
        logger.error("Vector store is empty. Run ingestion first:")
        logger.error("  python scripts/generate_sample_data.py")
        logger.error("  python scripts/ingest_documents.py")
        sys.exit(1)

    logger.info("Vector store has %d chunks indexed", store.count)
    logger.info("Running evaluation on %d queries...", len(EVAL_SAMPLES))

    samples = [
        EvalSample(query=s["query"], relevant_doc_ids=s["relevant_doc_ids"])
        for s in EVAL_SAMPLES
    ]

    results = evaluate_retrieval(samples, k=5)

    print("\n" + "=" * 60)
    print("  RETRIEVAL EVALUATION RESULTS")
    print("=" * 60)
    print(f"  Queries evaluated : {results['num_queries']}")
    print(f"  Top-K             : {results['k']}")
    k_val = results["k"]
    print(f"  Avg Precision@{k_val}  : {results[f'avg_precision@{k_val}']:.4f}")
    print(f"  Avg Recall@{k_val}     : {results[f'avg_recall@{k_val}']:.4f}")
    print(f"  Avg F1@{k_val}         : {results[f'avg_f1@{k_val}']:.4f}")
    print(f"  MRR               : {results['mrr']:.4f}")
    print("=" * 60)

    print("\nPer-query results:")
    for r in results["per_query"]:
        k_val = results["k"]
        p = r[f"precision@{k_val}"]
        rec = r[f"recall@{k_val}"]
        print(f"  [{p:.2f} P | {rec:.2f} R | {r['rr']:.2f} RR] {r['query'][:60]}")

    # Save results JSON
    out_path = Path("data/eval_results.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    logger.info("Results saved to %s", out_path)


if __name__ == "__main__":
    main()
