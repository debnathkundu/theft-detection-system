"""
Structured JSON logging configuration for all microservices.

Provides consistent logging format across services with correlation IDs
for distributed tracing.
"""

import logging
import json
import sys
from datetime import datetime
from typing import Any, Dict
import uuid
from contextvars import ContextVar

# Context variable for correlation ID (tracks requests across services)
correlation_id_var: ContextVar[str] = ContextVar('correlation_id', default='')


class JSONFormatter(logging.Formatter):
    """
    Custom formatter that outputs logs in JSON format.
    
    Each log entry includes:
    - timestamp: ISO 8601 format
    - level: Log level (INFO, ERROR, etc.)
    - message: Log message
    - service: Service name
    - correlation_id: Request tracking ID
    - extra: Any additional context
    """
    
    def __init__(self, service_name: str = "unknown"):
        super().__init__()
        self.service_name = service_name
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON string."""
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "message": record.getMessage(),
            "service": self.service_name,
            "correlation_id": correlation_id_var.get() or "none",
            "logger": record.name,
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add any extra fields from log call
        if hasattr(record, "extra_fields"):
            log_data.update(record.extra_fields)
        
        return json.dumps(log_data)


def get_logger(name: str, service_name: str = None) -> logging.Logger:
    """
    Get a configured logger with JSON formatting.
    
    Args:
        name: Logger name (usually __name__ of the module)
        service_name: Name of the microservice (e.g., "pos-integration-service")
        
    Returns:
        Configured logger instance
        
    Example:
        logger = get_logger(__name__, "pos-integration-service")
        logger.info("Processing transaction", extra={"extra_fields": {"txn_id": "123"}})
    """
    import os
    
    if service_name is None:
        service_name = os.getenv("SERVICE_NAME", "unknown")
    
    logger = logging.getLogger(name)
    
    # Avoid adding handlers multiple times
    if logger.handlers:
        return logger
    
    # Set log level from environment
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    logger.setLevel(getattr(logging, log_level))
    
    # Create console handler with JSON formatter
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter(service_name))
    logger.addHandler(handler)
    
    # Prevent propagation to root logger
    logger.propagate = False
    
    return logger


def set_correlation_id(correlation_id: str = None):
    """
    Set correlation ID for current request context.
    
    Args:
        correlation_id: Request tracking ID (generates new UUID if None)
    """
    if correlation_id is None:
        correlation_id = str(uuid.uuid4())
    correlation_id_var.set(correlation_id)
    return correlation_id


def get_correlation_id() -> str:
    """Get current correlation ID from context."""
    return correlation_id_var.get() or "none"
