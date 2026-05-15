"""
backend/main.py — FastAPI application factory with lifespan events.
v2.2 - Ultra-permissive CORS for local dev.
"""
from __future__ import annotations
import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.api.routes import router
from backend.config import get_settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logger.info("🚀 PRE-WARMING: Initializing AI components...")
    start_warm = time.time()
    try:
        from backend.data.embeddings import get_embedding_service
        from backend.data.vectorstore import get_vector_store
        from backend.tools.reranker import get_reranker
        _ = get_embedding_service()
        _ = get_vector_store()
        reranker = get_reranker()
        reranker._load_model()
        logger.info(f"✨ SYSTEMS WARMED in {time.time() - start_warm:.2f}s")
    except Exception as e:
        logger.error(f"❌ Warm-up failed: {e}")
    yield

def create_app() -> FastAPI:
    app = FastAPI(
        title="Novus API",
        version="1.0.0",
        lifespan=lifespan
    )

    # ❗ ULTRA-PERMISSIVE CORS (MUST BE FIRST)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["*"],
    )

    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        import traceback
        logger.error(f"CRASH: {traceback.format_exc()}")
        return JSONResponse(status_code=500, content={"detail": str(exc)})

    app.include_router(router)

    @app.get("/api/health")
    async def health():
        return {"status": "online", "version": "1.0.0"}

    @app.get("/")
    async def root():
        return {"message": "Novus API"}

    return app

app = create_app()
