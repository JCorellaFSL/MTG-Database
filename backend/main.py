#!/usr/bin/env python3
"""
MTG Master Suite Backend - Main Application

FastAPI backend service for the MTG Master Suite application.
Provides REST API endpoints for card database, deck building,
collection management, and AI-powered features.

Usage:
    python main.py
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.core.config import get_settings
from app.core.database import init_db
from app.api import cards, decks, collection, ai, users, sets, saved_searches

# Global settings
settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print("🚀 Starting MTG Master Suite Backend...")
    await init_db()
    print("✅ Database initialized")
    print(f"🌐 Server running on http://localhost:{settings.port}")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down MTG Master Suite Backend...")

# Create FastAPI application
app = FastAPI(
    title="MTG Master Suite API",
    description="Backend API for MTG Master Suite - Card database, deck building, collection management, and AI assistance",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:1420",  # Tauri default dev port
        "http://localhost:3000",  # React dev server
        "http://localhost:5173",  # Vite dev server
        "tauri://localhost",      # Tauri production
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/")
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "MTG Master Suite Backend API",
        "version": "0.1.0",
        "status": "healthy",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Detailed health check endpoint."""
    return {
        "status": "healthy",
        "database": "connected",
        "ai_service": "available" if settings.openai_api_key or settings.anthropic_api_key else "not_configured",
        "version": "0.1.0"
    }

# Include API routers
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(cards.router, prefix="/api/cards", tags=["cards"])
app.include_router(sets.router, prefix="/api/sets", tags=["sets"])
app.include_router(decks.router, prefix="/api/decks", tags=["decks"])
app.include_router(collection.router, prefix="/api/collection", tags=["collection"])
app.include_router(saved_searches.router, prefix="/api/saved-searches", tags=["saved-searches"])
app.include_router(ai.router, prefix="/api/ai", tags=["ai"])

# Global exception handler
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "status_code": exc.status_code}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "status_code": 500}
    )

if __name__ == "__main__":
    # Run the server
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )
