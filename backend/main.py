"""
FastAPI Main Application

This module initializes and configures the FastAPI application for the
PromptQA testing tool, including CORS, routers, middleware, and error handlers.
"""

import os
import sys
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError

# Add parent directory to path to allow imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import init_db, check_db_connection
from api.routes import (
    providers,
    test_cases,
    test_execution,
    results,
    evaluation
)


# Lifespan context manager for startup and shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for application startup and shutdown.

    Handles database initialization on startup and cleanup on shutdown.
    """
    # Startup
    print("Starting PromptQA API Server...")

    # Initialize database
    try:
        init_db()
        print("Database initialized successfully")
    except Exception as e:
        print(f"Warning: Database initialization failed: {e}")

    # Check database connection
    if check_db_connection():
        print("Database connection verified")
    else:
        print("Warning: Database connection check failed")

    print("Application startup complete")

    yield

    # Shutdown
    print("Shutting down PromptQA API Server...")


# Create FastAPI application
app = FastAPI(
    title="PromptQA API",
    description="API for testing and evaluating LLM prompts across multiple providers",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)


# Configure CORS
origins = [
    "http://localhost:3000",  # React dev server
    "http://localhost:8000",  # FastAPI dev server
    "http://localhost:5173",  # Vite dev server
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8000",
    "http://127.0.0.1:5173",
]

# Allow additional origins from environment variable
additional_origins = os.getenv("CORS_ORIGINS", "")
if additional_origins:
    origins.extend([origin.strip() for origin in additional_origins.split(",")])

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)


# Include routers
app.include_router(providers.router)
app.include_router(test_cases.router)
app.include_router(test_execution.router)
app.include_router(results.router)
app.include_router(evaluation.router)


# Root endpoint
@app.get("/", tags=["Root"])
def read_root():
    """
    Root endpoint providing API information.

    Returns:
        API information and available endpoints

    Example:
        GET /

        Response:
        {
            "message": "PromptQA API",
            "version": "1.0.0",
            "status": "healthy",
            "documentation": "/docs"
        }
    """
    return {
        "message": "PromptQA API",
        "version": "1.0.0",
        "status": "healthy",
        "documentation": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "providers": "/api/providers",
            "test_cases": "/api/test-cases",
            "test_execution": "/api/tests",
            "results": "/api/results",
            "evaluation": "/api/evaluation"
        }
    }


# Health check endpoint
@app.get("/health", tags=["Health"])
def health_check():
    """
    Health check endpoint for monitoring.

    Verifies that the API is running and database is accessible.

    Returns:
        Health status object

    Example:
        GET /health

        Response:
        {
            "status": "healthy",
            "database": "connected",
            "version": "1.0.0"
        }
    """
    db_status = "connected" if check_db_connection() else "disconnected"

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "database": db_status,
        "version": "1.0.0"
    }


# API info endpoint
@app.get("/api/info", tags=["Info"])
def api_info():
    """
    Get detailed API information.

    Returns comprehensive information about the API including
    available routes, features, and configuration.

    Returns:
        Detailed API information object

    Example:
        GET /api/info
    """
    return {
        "name": "PromptQA API",
        "version": "1.0.0",
        "description": "API for testing and evaluating LLM prompts across multiple providers",
        "features": [
            "Multi-provider LLM testing (OpenAI, Anthropic, Google, etc.)",
            "Automated test execution with multiple runs",
            "LLM-as-Judge evaluation with custom criteria",
            "Performance metrics (latency, tokens, cost)",
            "Test result history and comparison",
            "Export results to JSON/CSV"
        ],
        "supported_providers": [
            "OpenAI",
            "Anthropic",
            "Google",
            "OpenRouter",
            "Cohere",
            "Mistral",
            "Together.ai",
            "Custom endpoints"
        ],
        "evaluation_methods": [
            "Criteria-based (with presets)",
            "Expected output comparison",
            "No evaluation (performance only)"
        ],
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc",
            "openapi": "/openapi.json"
        }
    }


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle request validation errors.

    Returns a formatted error response for validation failures.
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "loc": error["loc"],
            "msg": error["msg"],
            "type": error["type"]
        })

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "detail": "Request validation failed",
            "errors": errors
        }
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    """
    Handle SQLAlchemy database errors.

    Returns a formatted error response for database failures.
    """
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Database Error",
            "detail": "A database error occurred",
            "message": str(exc) if os.getenv("DEBUG", "false").lower() == "true" else "Internal server error"
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle general uncaught exceptions.

    Returns a formatted error response for unexpected errors.
    """
    # Log the error (in production, use proper logging)
    print(f"Unhandled exception: {type(exc).__name__}: {str(exc)}")

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "detail": "An unexpected error occurred",
            "type": type(exc).__name__,
            "message": str(exc) if os.getenv("DEBUG", "false").lower() == "true" else "Internal server error"
        }
    )


# Middleware for request logging (optional, for debugging)
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Middleware to log all requests (for debugging).

    Enable by setting LOG_REQUESTS=true in environment.
    """
    if os.getenv("LOG_REQUESTS", "false").lower() == "true":
        print(f"{request.method} {request.url.path}")

    response = await call_next(request)
    return response


# Run the application (for development)
if __name__ == "__main__":
    import uvicorn

    # Get configuration from environment
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "true").lower() == "true"

    print(f"Starting server on {host}:{port}")
    print(f"Docs available at http://{host}:{port}/docs")

    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )
