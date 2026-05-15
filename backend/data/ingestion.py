"""
backend/data/ingestion.py — Data ingestion pipeline.

Handles:
  - PDF parsing (via PyMuPDF / fitz)
  - Markdown / plain-text parsing
  - Text cleaning (strip noise, normalize whitespace)
  - Metadata extraction (filename, page numbers, topic inference)
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class PageContent:
    page_number: int
    text: str


@dataclass
class ParsedDocument:
    doc_id: str
    title: str
    source_path: str
    doc_type: str  # pdf | markdown | text
    topic: str
    pages: list[PageContent] = field(default_factory=list)

    @property
    def full_text(self) -> str:
        return "\n\n".join(p.text for p in self.pages)

    @property
    def total_chars(self) -> int:
        return sum(len(p.text) for p in self.pages)


# ── Text cleaning ─────────────────────────────────────────────────

def clean_text(text: str) -> str:
    """Strip noise from extracted text."""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[^\S\n]+", " ", text)
    lines = [line.strip() for line in text.split("\n")]
    text = "\n".join(lines)
    text = re.sub(r"(?i)page\s+\d+\s*(of\s+\d+)?", "", text)
    return text.strip()


# ── Topic inference ───────────────────────────────────────────────

_TOPIC_KEYWORDS: dict[str, list[str]] = {
    "kubernetes": ["kubernetes", "k8s", "kubectl", "pod", "deployment", "helm"],
    "docker": ["docker", "container", "dockerfile", "docker-compose", "image"],
    "fastapi": ["fastapi", "uvicorn", "starlette", "pydantic", "openapi"],
    "python": ["python", "pip", "virtualenv", "pytest"],
    "kafka": ["kafka", "broker", "consumer", "producer", "zookeeper"],
    "networking": ["dns", "tcp", "http", "ssl", "tls", "proxy", "firewall"],
    "security": ["authentication", "authorization", "oauth", "jwt", "rbac"],
    "database": ["postgresql", "mysql", "mongodb", "redis", "sql", "database"],
    "general_it": ["troubleshoot", "incident", "sop", "runbook", "sla"],
}


def infer_topic(text: str, filename: str = "") -> str:
    combined = (filename + " " + text[:2000]).lower()
    scores: dict[str, int] = {}
    for topic, keywords in _TOPIC_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in combined)
        if score > 0:
            scores[topic] = score
    return max(scores, key=scores.get) if scores else "general"


# ── PDF parsing ───────────────────────────────────────────────────

def parse_pdf(filepath: Path) -> ParsedDocument:
    doc_id = filepath.stem
    pages: list[PageContent] = []
    try:
        import fitz
        pdf = fitz.open(str(filepath))
        for page_num in range(len(pdf)):
            raw_text = pdf[page_num].get_text("text")
            cleaned = clean_text(raw_text)
            if cleaned:
                pages.append(PageContent(page_number=page_num + 1, text=cleaned))
        pdf.close()
        logger.info("Parsed PDF: %s (%d pages)", filepath.name, len(pages))
    except ImportError:
        logger.warning("PyMuPDF not installed — skipping %s", filepath.name)
    except Exception as exc:
        logger.error("Error parsing PDF %s: %s", filepath.name, exc)

    full_text = "\n\n".join(p.text for p in pages)
    return ParsedDocument(
        doc_id=doc_id,
        title=filepath.stem.replace("_", " ").replace("-", " ").title(),
        source_path=str(filepath),
        doc_type="pdf",
        topic=infer_topic(full_text, filepath.name),
        pages=pages,
    )


# ── Markdown / text parsing ──────────────────────────────────────

def parse_text_file(filepath: Path) -> ParsedDocument:
    doc_id = filepath.stem
    try:
        raw = filepath.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        logger.error("Error reading %s: %s", filepath.name, exc)
        raw = ""

    cleaned = clean_text(raw)
    sections = re.split(r"\n(?=#{1,3}\s)", cleaned) if cleaned else []
    pages: list[PageContent] = []
    for idx, section in enumerate(sections):
        section = section.strip()
        if section:
            pages.append(PageContent(page_number=idx + 1, text=section))
    if not pages and cleaned:
        pages.append(PageContent(page_number=1, text=cleaned))

    suffix = filepath.suffix.lower()
    doc_type = "markdown" if suffix in (".md", ".mdx") else "text"
    logger.info("Parsed %s: %s (%d sections)", doc_type, filepath.name, len(pages))

    return ParsedDocument(
        doc_id=doc_id,
        title=filepath.stem.replace("_", " ").replace("-", " ").title(),
        source_path=str(filepath),
        doc_type=doc_type,
        topic=infer_topic(cleaned, filepath.name),
        pages=pages,
    )


# ── Dispatcher ────────────────────────────────────────────────────

_PARSERS = {
    ".pdf": parse_pdf,
    ".md": parse_text_file,
    ".mdx": parse_text_file,
    ".txt": parse_text_file,
    ".rst": parse_text_file,
}


def parse_document(filepath: Path) -> ParsedDocument | None:
    suffix = filepath.suffix.lower()
    parser = _PARSERS.get(suffix)
    if parser is None:
        logger.warning("Unsupported file type: %s", suffix)
        return None
    return parser(filepath)


def ingest_directory(directory: Path) -> list[ParsedDocument]:
    directory = Path(directory)
    if not directory.is_dir():
        logger.error("Not a directory: %s", directory)
        return []
    documents: list[ParsedDocument] = []
    supported = set(_PARSERS.keys())
    for filepath in sorted(directory.rglob("*")):
        if filepath.is_file() and filepath.suffix.lower() in supported:
            doc = parse_document(filepath)
            if doc and doc.pages:
                documents.append(doc)
    logger.info("Ingested %d documents from %s", len(documents), directory)
    return documents
