"""
Event Service - Main FastAPI Application (TEMPLATE)

TODO for Junior Developer:
1. Review this file - it's mostly complete
2. Uncomment the router import when you implement events.py
3. Update the port number if needed (currently 8003)
4. Test the /health endpoint works
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import time

# TODO: Uncomment this when you implement events.py
# from app.api.v1.endpoints import events
from app.core.config import settings
from shared.utils.logger import get_logger, set_correlation_id
from shared.database.base import close_db

logger = get_logger(__name__, service_name="event-service")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for FastAPI application."""
    logger.info("Starting Event Service")
    yield
    logger.info("Shutting down Event Service")
    await close_db()


# Create FastAPI application
app = FastAPI(
    title="Event Service",
    description="Manages AI-detected theft events and reviews",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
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
    """Middleware to add correlation ID for distributed tracing."""
    correlation_id = request.headers.get("X-Correlation-ID")
    correlation_id = set_correlation_id(correlation_id)
    
    logger.info(
        f"Incoming request: {request.method} {request.url.path}",
        extra={"extra_fields": {
            "method": request.method,
            "path": request.url.path,
            "correlation_id": correlation_id
        }}
    )
    
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    response.headers["X-Correlation-ID"] = correlation_id
    response.headers["X-Process-Time"] = str(process_time)
    
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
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


# TODO: Uncomment this when you implement events.py
# app.include_router(
#     events.router,
#     prefix="/api/v1",
#     tags=["Events"]
# )


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint - THIS WORKS! Test it first.
    
    Test with:
    curl http://localhost:8003/health
    """
    return {
        "status": "healthy",
        "service": "event-service",
        "version": "1.0.0",
        "note": "Template service - implement endpoints in events.py"
    }


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with service information."""
    return {
        "service": "Event Service (Template)",
        "version": "1.0.0",
        "description": "Manages AI-detected theft events",
        "docs": "/docs",
        "todo": "Implement endpoints in app/api/v1/endpoints/events.py"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8003,
        reload=True,
        log_level="info"
    )
