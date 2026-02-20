"""Simple API Key authentication"""
from fastapi import HTTPException, Header
from typing import Optional
import os

VALID_API_KEYS = {
    "transight-demo-key-2024": "demo_client",
    "transight-bank-key-2024": "bank_client",
    "transight-dev-key-2024": "dev_client",
}

def verify_api_key(x_api_key: Optional[str] = Header(None)) -> str:
    """Verify API key from header. Returns client_id."""
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="API key required in X-API-Key header")
    if x_api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return VALID_API_KEYS[x_api_key]
