"""
POS Integration Service - Main FastAPI Application

This service receives transaction events from external POS systems and stores
them in the database for processing by the AI theft detection pipeline.

Endpoints:
- POST /api/v1/pos/events - Receive POS transaction events
- GET /health - Health check endpoint
"""

import sys
import os

# Add parent directory to path to import shared modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import time

from app.api.v1.endpoints import pos_events
from app.core.config import settings
from shared.utils.logger import get_logger, set_correlation_id
from shared.database.base import init_db, close_db

# Initialize logger
logger = get_logger(__name__, service_name="pos-integration-service")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle manager for FastAPI application.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting POS Integration Service")
    await init_db()
    logger.info("Database initialized successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down POS Integration Service")
    await close_db()
    logger.info("Database connections closed")


# Create FastAPI application
app = FastAPI(
    title="POS Integration Service",
    description="Receives and processes POS transaction events for theft detection",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_correlation_id(request: Request, call_next):
    """
    Middleware to add correlation ID to each request for distributed tracing.
    """
    # Get or generate correlation ID
    correlation_id = request.headers.get("X-Correlation-ID")
    correlation_id = set_correlation_id(correlation_id)
    
    # Log incoming request
    logger.info(
        f"Incoming request: {request.method} {request.url.path}",
        extra={"extra_fields": {
            "method": request.method,
            "path": request.url.path,
            "correlation_id": correlation_id
        }}
    )
    
    # Process request
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    # Add correlation ID to response headers
    response.headers["X-Correlation-ID"] = correlation_id
    response.headers["X-Process-Time"] = str(process_time)
    
    # Log response
    logger.info(
        f"Request completed: {response.status_code}",
        extra={"extra_fields": {
            "status_code": response.status_code,
            "process_time": process_time,
            "correlation_id": correlation_id
        }}
    )
    
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler for unhandled errors.
    """
    logger.error(
        f"Unhandled exception: {str(exc)}",
        exc_info=True,
        extra={"extra_fields": {
            "path": request.url.path,
            "method": request.method
        }}
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "Internal server error",
            "error_code": "INTERNAL_ERROR"
        }
    )


# Include routers
app.include_router(
    pos_events.router,
    prefix="/api/v1/pos",
    tags=["POS Events"]
)


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint for monitoring.
    
    Returns:
        dict: Service health status
    """
    return {
        "status": "healthy",
        "service": "pos-integration-service",
        "version": "1.0.0"
    }


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint with service information.
    """
    return {
        "service": "POS Integration Service",
        "version": "1.0.0",
        "description": "Receives transaction events from POS systems",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )
