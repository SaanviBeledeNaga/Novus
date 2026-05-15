"""
backend/auth.py — API Key authentication dependency for FastAPI.
"""
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

from backend.config import get_settings

_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: str = Security(_api_key_header)) -> str:
    """
    FastAPI dependency: validates the X-API-Key header.
    Disabled for local development to ensure immediate connectivity.
    """
    return api_key or "local-dev-key"
