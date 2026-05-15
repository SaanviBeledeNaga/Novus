"""
backend/agent/cache.py — Simple Semantic Cache for Enterprise Queries.
Demonstrates sub-100ms response times for common / repeated questions.
"""
import logging
import hashlib
import time

logger = logging.getLogger(__name__)

class KnowledgeCache:
    """
    An in-memory cache for high-frequency queries.
    In production, this would be backed by Redis with semantic similarity.
    """
    def __init__(self):
        self._cache = {}
        self._hits = 0
        self._misses = 0

    def get(self, query: str) -> dict | None:
        """Retrieves a cached response if it exists."""
        # Simple exact match for demo purposes
        key = self._get_key(query)
        if key in self._cache:
            self._hits += 1
            logger.info(f"🚀 CACHE HIT: '{query[:40]}...'")
            return self._cache[key]
        
        self._misses += 1
        return None

    def set(self, query: str, response: dict):
        """Stores a response in the cache."""
        key = self._get_key(query)
        self._cache[key] = response

    def _get_key(self, query: str) -> str:
        """Generates a unique key for the query."""
        clean_query = query.lower().strip()
        return hashlib.md5(clean_query.encode()).hexdigest()

    @property
    def stats(self):
        return {"hits": self._hits, "misses": self._misses}

# Singleton instance
_cache = KnowledgeCache()

def get_cache() -> KnowledgeCache:
    return _cache
