"""
backend/config.py — Application settings via Pydantic BaseSettings.
All values are read from environment variables (or .env file).
"""
from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).parent.parent / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── LLM ────────────────────────────────────────────────────────
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    groq_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"
    llm_provider: str = "groq"          # openai | anthropic | ollama | groq | mock
    llm_model: str = "llama3-8b-8192"
    llm_temperature: float = 0.2
    llm_max_tokens: int = 1024
    mock_llm: bool = False

    # ── Embedding ──────────────────────────────────────────────────
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_batch_size: int = 64

    # ── Vector Store ───────────────────────────────────────────────
    vector_db_type: str = "chroma"      # chroma | qdrant
    chroma_db_path: str = "./data/chroma_db"
    chroma_collection: str = "enterprise_docs"
    qdrant_url: str = ""                # e.g. https://...cloud.qdrant.io
    qdrant_api_key: str = ""
    top_k: int = 5
    use_reranker: bool = False
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-12-v2"

    # ── Chunking ───────────────────────────────────────────────────
    chunk_size: int = 750
    chunk_overlap: int = 100

    # ── Data Paths ─────────────────────────────────────────────────
    documents_path: str = "./data/documents"
    tickets_csv_path: str = "./data/tickets/tickets_advanced.csv"

    # ── Guardrails ─────────────────────────────────────────────────
    confidence_threshold: float = 0.65
    escalation_email: str = "support@company.com"

    # ── API Auth ───────────────────────────────────────────────────
    api_secret_key: str = "dev-secret-key-change-in-production"
    api_key_header: str = "X-API-Key"

    # ── Server ─────────────────────────────────────────────────────
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173", "*"]

    # ── Logging ────────────────────────────────────────────────────
    log_level: str = "INFO"
    log_format: str = "text"           # text | json

    @property
    def chroma_db_abs_path(self) -> Path:
        return Path(self.chroma_db_path).resolve()

    @property
    def documents_abs_path(self) -> Path:
        return Path(self.documents_path).resolve()

    @property
    def tickets_csv_abs_path(self) -> Path:
        return Path(self.tickets_csv_path).resolve()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached singleton Settings instance."""
    return Settings()
