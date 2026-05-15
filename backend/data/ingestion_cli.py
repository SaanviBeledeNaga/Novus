import os
import sys
from pathlib import Path
import logging

# Ensure project root is in path
sys.path.append(str(Path(__file__).parent.parent.parent))

from backend.data.ingestion import ingest_directory
from backend.data.vectorstore import get_vector_store
from backend.config import get_settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ingestion_cli")

def main():
    settings = get_settings()
    doc_path = Path(settings.documents_path)
    
    if not doc_path.exists():
        logger.info("Creating documents directory at %s", doc_path)
        doc_path.mkdir(parents=True, exist_ok=True)
    
    print(f"\n📂 [INGEST] Scanning directory: {doc_path}")
    docs = ingest_directory(doc_path)
    
    if not docs:
        print("⚠️ [INGEST] No documents found to ingest. Please add some PDFs or .txt files to the data/documents folder.")
        return

    print(f"📦 [INGEST] Parsed {len(docs)} documents. Indexing into Vector Store...")
    
    store = get_vector_store()
    # Ingestion into vector store
    for doc in docs:
        print(f"  -> Indexing: {doc.title}")
        store.add_document(doc)
    
    print("\n✅ [INGEST] Done! Your documents are now ready for RAG.")

if __name__ == "__main__":
    main()
