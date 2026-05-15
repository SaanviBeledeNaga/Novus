"""
backend/tools/reranker.py — Cross-Encoder Reranking for RAG.
Implements a re-scoring layer to improve retrieval precision.
"""
import logging
import time
from typing import Any
from backend.config import get_settings

logger = logging.getLogger(__name__)

class Reranker:
    """
    Reranks a list of retrieved chunks using a cross-encoder model.
    This ensures that the chunks most relevant to the query are prioritized for the LLM.
    """
    def __init__(self):
        self.settings = get_settings()
        self.enabled = self.settings.use_reranker
        self._model = None

    def _load_model(self):
        if self._model is None:
            try:
                from sentence_transformers import CrossEncoder
                logger.info(f"Loading reranker model: {self.settings.reranker_model}")
                self._model = CrossEncoder(self.settings.reranker_model)
            except Exception as e:
                logger.error(f"Failed to load reranker: {e}")
                self.enabled = False

    def rerank(self, query: str, chunks: list[Any], top_n: int = 3) -> list[Any]:
        """
        Takes the query and initial retrieved chunks, re-scores them,
        and returns the top_n most relevant ones.
        """
        if not self.enabled or not chunks:
            return chunks[:top_n]

        start_time = time.time()
        self._load_model()
        
        if self._model is None:
            return chunks[:top_n]

        try:
            # Prepare pairs for the cross-encoder
            pairs = [[query, chunk.content] for chunk in chunks]
            scores = self._model.predict(pairs)
            
            # Update scores and sort
            for i, chunk in enumerate(chunks):
                # Normalize cross-encoder score to 0-1 (approximate)
                chunk.relevance_score = float(scores[i])
                
            # Sort by new score
            sorted_chunks = sorted(chunks, key=lambda x: x.relevance_score, reverse=True)
            
            duration = time.time() - start_time
            logger.info(f"Reranked {len(chunks)} chunks in {duration:.3f}s")
            return sorted_chunks[:top_n]
            
        except Exception as e:
            logger.error(f"Reranking execution failed: {e}")
            return chunks[:top_n]

# Singleton instance
_reranker = Reranker()

def get_reranker() -> Reranker:
    return _reranker
