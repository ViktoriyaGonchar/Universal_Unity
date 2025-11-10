"""
Main FastAPI application for Universal Unity
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.core.init_db import init_app
from app.api.v1 import api_router
import os

# Initialize application directories
init_app()

app = FastAPI(
    title="Universal Unity",
    description="Comprehensive Development Platform - Рай для человека-разработчика",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")

# Mount static files
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Mount uploads directory for accessing generated files
uploads_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), settings.UPLOAD_DIR)
if os.path.exists(uploads_dir):
    app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Universal Unity",
        "version": "0.1.0",
        "description": "Comprehensive Development Platform",
        "docs": "/docs",
        "demo": "/demo",
        "health": "/health"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/demo")
async def demo_redirect():
    """Redirect to demo page"""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/static/index.html")

