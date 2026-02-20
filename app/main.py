"""
Transight - Multimodal Omni-Channel Conversation Intelligence Backend
Domain: Banking | Built for Hackathon by Kripa, Haneen & Krishnendu
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import uvicorn

from app.routers import analyze, health, config
from app.core.auth import verify_api_key

app = FastAPI(
    title="Transight - Conversation Intelligence API",
    description="Multimodal customer conversation analysis for banking & enterprise",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["Health"])
app.include_router(analyze.router, prefix="/api/v1", tags=["Analysis"])
app.include_router(config.router, prefix="/api/v1", tags=["Configuration"])

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
