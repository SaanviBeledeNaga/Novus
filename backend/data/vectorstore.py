"""
backend/data/vectorstore.py — Vector store operations (Chroma / Qdrant).

Provides a common interface for local development (Chroma) and 
cloud-ready deployment (Qdrant).
"""
from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class RetrievedChunk:
    """A single retrieved chunk from the vector store."""
    chunk_id: str
    doc_id: str
    content: str
    source: str
    page: int
    topic: str
    doc_type: str
    relevance_score: float      # 0.0 – 1.0 (1 = most similar)
    chunk_index: int = 0


class VectorStoreInterface:
    def add_chunks(self, contents: list[str], embeddings: list[list[float]], metadatas: list[dict], ids: list[str] | None = None) -> list[str]:
        raise NotImplementedError

    def query(self, query_embedding: list[float], top_k: int = 5, where: dict | None = None) -> list[RetrievedChunk]:
        raise NotImplementedError

    def count(self) -> int:
        raise NotImplementedError

    def add_document(self, doc: Any) -> list[str]:
        """High-level method to add a ParsedDocument to the store."""
        from backend.data.embeddings import get_embedding_service
        from backend.data.ingestion import ParsedDocument
        
        if not isinstance(doc, ParsedDocument):
            return []
            
        embedder = get_embedding_service()
        chunks = []
        metadatas = []
        
        for page in doc.pages:
            # Simple chunking for now
            text = page.text
            chunks.append(text)
            metadatas.append({
                "doc_id": doc.doc_id,
                "source": doc.source_path,
                "page": page.page_number,
                "topic": doc.topic,
                "doc_type": doc.doc_type,
                "title": doc.title
            })
            
        embeddings = embedder.embed_batch(chunks)
        return self.add_chunks(chunks, embeddings, metadatas)

    def reset(self) -> None:
        raise NotImplementedError


class ChromaVectorStore(VectorStoreInterface):
    def __init__(self, db_path: str, collection_name: str):
        import chromadb
        from chromadb.config import Settings as ChromaSettings
        Path(db_path).mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=db_path, settings=ChromaSettings(anonymized_telemetry=False))
        self.collection = self.client.get_or_create_collection(name=collection_name, metadata={"hnsw:space": "cosine"})

    def add_chunks(self, contents, embeddings, metadatas, ids=None):
        if ids is None: ids = [str(uuid.uuid4()) for _ in contents]
        self.collection.add(ids=ids, embeddings=embeddings, documents=contents, metadatas=metadatas)
        return ids

    def query(self, query_embedding, top_k=5, where=None):
        kwargs = {"query_embeddings": [query_embedding], "n_results": min(top_k, max(self.count(), 1)), "include": ["documents", "metadatas", "distances"]}
        if where: kwargs["where"] = where
        results = self.collection.query(**kwargs)
        chunks = []
        if not results or not results.get("ids"): return chunks
        for chunk_id, content, meta, dist in zip(results["ids"][0], results["documents"][0], results["metadatas"][0], results["distances"][0]):
            relevance = max(0.0, 1.0 - dist / 2.0)
            chunks.append(RetrievedChunk(chunk_id=chunk_id, doc_id=meta.get("doc_id", ""), content=content, source=meta.get("source", ""), page=int(meta.get("page", 0)), topic=meta.get("topic", "general"), doc_type=meta.get("doc_type", ""), relevance_score=relevance, chunk_index=int(meta.get("chunk_index", 0))))
        return chunks

    def count(self): return self.collection.count()
    def reset(self):
        self.client.delete_collection(self.collection.name)
        self.collection = self.client.get_or_create_collection(name=self.collection.name)


class QdrantVectorStore(VectorStoreInterface):
    def __init__(self, url: str, api_key: str, collection_name: str):
        from qdrant_client import QdrantClient
        self.collection_name = collection_name
        self.client = QdrantClient(url=url, api_key=api_key)
        self._ensure_collection()

    def _ensure_collection(self):
        from qdrant_client.http import models
        collections = self.client.get_collections().collections
        if not any(c.name == self.collection_name for c in collections):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
            )

    def add_chunks(self, contents, embeddings, metadatas, ids=None):
        from qdrant_client.http import models
        if ids is None: ids = [str(uuid.uuid4()) for _ in contents]
        points = [
            models.PointStruct(id=idx, vector=emb, payload={"content": doc, **meta})
            for idx, emb, doc, meta in zip(ids, embeddings, contents, metadatas)
        ]
        self.client.upsert(collection_name=self.collection_name, points=points)
        return ids

    def query(self, query_embedding, top_k=5, where=None):
        results = self.client.search(collection_name=self.collection_name, query_vector=query_embedding, limit=top_k)
        chunks = []
        for res in results:
            p = res.payload
            chunks.append(RetrievedChunk(chunk_id=str(res.id), doc_id=p.get("doc_id", ""), content=p.get("content", ""), source=p.get("source", ""), page=int(p.get("page", 0)), topic=p.get("topic", "general"), doc_type=p.get("doc_type", ""), relevance_score=res.score, chunk_index=int(p.get("chunk_index", 0))))
        return chunks

    def count(self): return self.client.get_collection(self.collection_name).points_count
    def reset(self):
        self.client.delete_collection(self.collection_name)
        self._ensure_collection()


@lru_cache(maxsize=1)
def get_vector_store() -> VectorStoreInterface:
    from backend.config import get_settings
    s = get_settings()
    if s.vector_db_type.lower() == "qdrant" and s.qdrant_url:
        return QdrantVectorStore(url=s.qdrant_url, api_key=s.qdrant_api_key, collection_name=s.chroma_collection)
    return ChromaVectorStore(db_path=s.chroma_db_path, collection_name=s.chroma_collection)
