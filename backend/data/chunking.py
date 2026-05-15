"""
backend/data/chunking.py — Text chunking with overlap.

Uses a recursive character-based splitter that preserves sentence/paragraph
boundaries where possible.  Default: 750 chars per chunk, 100 char overlap.
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class TextChunk:
    """A single chunk of text with its metadata."""
    content: str
    chunk_index: int
    start_char: int
    end_char: int
    metadata: dict = field(default_factory=dict)


class RecursiveChunker:
    """
    Split text recursively by a hierarchy of separators, targeting a
    configurable chunk size with overlap.
    """

    DEFAULT_SEPARATORS = ["\n\n", "\n", ". ", "! ", "? ", "; ", ", ", " ", ""]

    def __init__(
        self,
        chunk_size: int = 750,
        chunk_overlap: int = 100,
        separators: list[str] | None = None,
    ):
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be < chunk_size")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = separators or self.DEFAULT_SEPARATORS

    # ── public API ──────────────────────────────────────────────

    def split_text(self, text: str, metadata: dict | None = None) -> list[TextChunk]:
        """
        Split *text* into overlapping chunks.
        Attaches optional *metadata* to every chunk.
        """
        metadata = metadata or {}
        raw_chunks = self._split(text, self.separators)
        merged = self._merge_with_overlap(raw_chunks)

        results: list[TextChunk] = []
        cursor = 0
        for idx, chunk_text in enumerate(merged):
            start = text.find(chunk_text, cursor)
            if start == -1:
                start = cursor
            end = start + len(chunk_text)
            results.append(
                TextChunk(
                    content=chunk_text.strip(),
                    chunk_index=idx,
                    start_char=start,
                    end_char=end,
                    metadata={**metadata},
                )
            )
            cursor = max(cursor, start + 1)

        logger.info(
            "Chunked %d chars → %d chunks (size=%d, overlap=%d)",
            len(text), len(results), self.chunk_size, self.chunk_overlap,
        )
        return results

    # ── internals ───────────────────────────────────────────────

    def _split(self, text: str, separators: list[str]) -> list[str]:
        """Recursively split text by the first effective separator."""
        if not text:
            return []

        final_chunks: list[str] = []

        # Find the best separator that appears in the text
        separator = ""
        for sep in separators:
            if sep == "":
                separator = sep
                break
            if sep in text:
                separator = sep
                break

        if separator:
            splits = text.split(separator)
        else:
            splits = list(text)

        good_splits: list[str] = []
        for piece in splits:
            if len(piece) < self.chunk_size:
                good_splits.append(piece)
            else:
                # Flush accumulated good splits
                if good_splits:
                    merged = self._join(good_splits, separator)
                    final_chunks.extend(merged)
                    good_splits = []
                # Recursively split the oversized piece with the next separator
                remaining_seps = separators[separators.index(separator) + 1 :] if separator in separators else separators[1:]
                if remaining_seps:
                    sub_chunks = self._split(piece, remaining_seps)
                    final_chunks.extend(sub_chunks)
                else:
                    final_chunks.append(piece)

        if good_splits:
            merged = self._join(good_splits, separator)
            final_chunks.extend(merged)

        return final_chunks

    def _join(self, pieces: list[str], separator: str) -> list[str]:
        """Join small pieces into chunks that fit within chunk_size."""
        chunks: list[str] = []
        current = ""
        for piece in pieces:
            candidate = (current + separator + piece).strip() if current else piece.strip()
            if len(candidate) <= self.chunk_size:
                current = candidate
            else:
                if current:
                    chunks.append(current)
                current = piece.strip()
        if current:
            chunks.append(current)
        return chunks

    def _merge_with_overlap(self, chunks: list[str]) -> list[str]:
        """Add overlapping context between consecutive chunks."""
        if not chunks or self.chunk_overlap == 0:
            return chunks

        merged: list[str] = []
        for i, chunk in enumerate(chunks):
            if i == 0:
                merged.append(chunk)
            else:
                # Prepend the last N chars of the previous chunk
                prev = chunks[i - 1]
                overlap_text = prev[-self.chunk_overlap :] if len(prev) > self.chunk_overlap else prev
                combined = (overlap_text + " " + chunk).strip()
                # Don't let overlap push us way past chunk_size
                if len(combined) > self.chunk_size * 1.3:
                    merged.append(chunk)
                else:
                    merged.append(combined)
        return merged


def get_chunker() -> RecursiveChunker:
    """Factory using application settings."""
    from backend.config import get_settings
    settings = get_settings()
    return RecursiveChunker(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
