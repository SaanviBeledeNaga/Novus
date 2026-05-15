"""
scripts/ingest_documents.py — CLI to run the full ingestion pipeline.

Usage:
  python scripts/ingest_documents.py
  python scripts/ingest_documents.py --path data/documents --reset
"""
import argparse
import logging
import sys
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Ingest documents into the vector store")
    parser.add_argument("--path", default="data/documents", help="Path to documents directory")
    parser.add_argument("--reset", action="store_true", help="Clear vector store before ingesting")
    args = parser.parse_args()

    from backend.config import get_settings
    from backend.data.chunking import get_chunker
    from backend.data.embeddings import get_embedding_service
    from backend.data.ingestion import ingest_directory
    from backend.data.vectorstore import get_vector_store

    settings = get_settings()
    docs_path = Path(args.path)

    if not docs_path.exists():
        logger.error("Documents path not found: %s", docs_path)
        logger.info("Run: python scripts/generate_sample_data.py first")
        sys.exit(1)

    start = time.time()
    store = get_vector_store()

    if args.reset:
        store.reset()
        logger.info("Vector store cleared.")

    chunker = get_chunker()
    embedder = get_embedding_service()
    logger.info("Embedding model: %s (dim=%d)", settings.embedding_model, embedder.dimension)

    documents = ingest_directory(docs_path)
    if not documents:
        logger.warning("No documents found in %s", docs_path)
        sys.exit(0)

    total_chunks = 0
    errors = 0

    for doc in documents:
        logger.info("Processing: %s (%s, %d pages)", doc.title, doc.doc_type, len(doc.pages))
        for page in doc.pages:
            try:
                chunks = chunker.split_text(
                    page.text,
                    metadata={
                        "doc_id": doc.doc_id,
                        "source": doc.source_path,
                        "doc_type": doc.doc_type,
                        "topic": doc.topic,
                        "page": page.page_number,
                    },
                )
                if not chunks:
                    continue

                contents = [c.content for c in chunks]
                metas = [{**c.metadata, "chunk_index": c.chunk_index} for c in chunks]
                embeddings = embedder.embed_batch(contents)
                ids = [f"{doc.doc_id}-p{page.page_number}-c{c.chunk_index}" for c in chunks]

                store.add_chunks(contents=contents, embeddings=embeddings, metadatas=metas, ids=ids)
                total_chunks += len(chunks)
            except Exception as exc:
                logger.error("Error on %s page %d: %s", doc.doc_id, page.page_number, exc)
                errors += 1

    elapsed = time.time() - start
    logger.info("="*50)
    logger.info("Ingestion complete!")
    logger.info("  Documents : %d", len(documents))
    logger.info("  Chunks    : %d", total_chunks)
    logger.info("  Errors    : %d", errors)
    logger.info("  Duration  : %.1fs", elapsed)
    logger.info("  Total indexed: %d chunks", store.count)


if __name__ == "__main__":
    main()
