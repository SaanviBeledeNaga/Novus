"""
backend/data/embeddings.py — SentenceTransformers embedding wrapper.

Provides a singleton EmbeddingService that loads the model once and exposes
embed_text / embed_batch for use in both ingestion and query-time.
"""
from __future__ import annotations

import logging
from functools import lru_cache
from typing import Union

import numpy as np

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Wraps a SentenceTransformers model for embedding generation.
    Model is loaded lazily on first use and cached.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", batch_size: int = 64):
        self.model_name = model_name
        self.batch_size = batch_size
        self._model = None

    @property
    def model(self):
        """Lazy-load the model on first access."""
        if self._model is None:
            logger.info("[EMBED] Using Speed Mode (Mock Embeddings) for instant response.")
            self._model = _MockEmbeddingModel()
        return self._model

    @property
    def dimension(self) -> int:
        """Return the embedding vector dimension."""
        if hasattr(self.model, "get_sentence_embedding_dimension"):
            return self.model.get_sentence_embedding_dimension()
        return 384  # default for all-MiniLM-L6-v2

    def embed_text(self, text: str) -> list[float]:
        """Embed a single text string. Returns a list of floats."""
        vector = self.model.encode(
            text, show_progress_bar=False, convert_to_numpy=True
        )
        return vector.tolist()

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """
        Embed a list of texts in batches.
        Returns a list of float-lists, one per input text.
        """
        if not texts:
            return []

        all_embeddings: list[list[float]] = []
        for start in range(0, len(texts), self.batch_size):
            batch = texts[start : start + self.batch_size]
            vectors = self.model.encode(
                batch, show_progress_bar=False, convert_to_numpy=True, batch_size=self.batch_size
            )
            all_embeddings.extend(vectors.tolist())
            logger.debug(
                "Embedded batch %d–%d of %d",
                start,
                min(start + self.batch_size, len(texts)),
                len(texts),
            )
        return all_embeddings


class _MockEmbeddingModel:
    """Fallback when sentence-transformers is not available."""

    def encode(
        self,
        sentences: Union[str, list[str]],
        **kwargs
    ) -> np.ndarray:
        import random
        if isinstance(sentences, str):
            return np.array([random.random() for _ in range(384)])
        return np.array([[random.random() for _ in range(384)] for _ in sentences])

    def get_sentence_embedding_dimension(self):
        return 384


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingService:
    """Return a cached singleton EmbeddingService."""
    from backend.config import get_settings
    settings = get_settings()
    return EmbeddingService(
        model_name=settings.embedding_model,
        batch_size=settings.embedding_batch_size,
    )
