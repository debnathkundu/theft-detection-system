"""
Standard response wrappers for consistent API responses.

Use these helper functions to maintain consistent response format
across all microservices.
"""

from typing import Any, Optional
from datetime import datetime


def success_response(
    data: Any,
    message: str = "Success",
    status_code: int = 200
) -> dict:
    """
    Create a standardized success response.
    
    Args:
        data: Response data (can be dict, list, or any JSON-serializable object)
        message: Success message
        status_code: HTTP status code
        
    Returns:
        Dictionary with standardized success format
        
    Example:
        return success_response(
            data={"transaction_id": "txn_123"},
            message="Transaction created successfully"
        )
        
        Output:
        {
            "success": true,
            "message": "Transaction created successfully",
            "data": {"transaction_id": "txn_123"},
            "timestamp": "2026-05-01T10:30:00Z"
        }
    """
    return {
        "success": True,
        "message": message,
        "data": data,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


def error_response(
    message: str,
    error_code: Optional[str] = None,
    details: Optional[dict] = None,
    status_code: int = 400
) -> dict:
    """
    Create a standardized error response.
    
    Args:
        message: Error message for the user
        error_code: Machine-readable error code (e.g., "INVALID_TRANSACTION")
        details: Additional error details (e.g., validation errors)
        status_code: HTTP status code
        
    Returns:
        Dictionary with standardized error format
        
    Example:
        return error_response(
            message="Transaction validation failed",
            error_code="VALIDATION_ERROR",
            details={"field": "transaction_id", "issue": "Required field missing"}
        )
        
        Output:
        {
            "success": false,
            "message": "Transaction validation failed",
            "error_code": "VALIDATION_ERROR",
            "details": {"field": "transaction_id", "issue": "Required field missing"},
            "timestamp": "2026-05-01T10:30:00Z"
        }
    """
    response = {
        "success": False,
        "message": message,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    if error_code:
        response["error_code"] = error_code
    
    if details:
        response["details"] = details
    
    return response


def paginated_response(
    items: list,
    total: int,
    page: int,
    page_size: int,
    message: str = "Success"
) -> dict:
    """
    Create a standardized paginated response.
    
    Args:
        items: List of items for current page
        total: Total number of items across all pages
        page: Current page number (1-indexed)
        page_size: Number of items per page
        message: Success message
        
    Returns:
        Dictionary with paginated response format
        
    Example:
        return paginated_response(
            items=[{"id": 1}, {"id": 2}],
            total=100,
            page=1,
            page_size=10
        )
        
        Output:
        {
            "success": true,
            "message": "Success",
            "data": [{"id": 1}, {"id": 2}],
            "pagination": {
                "total": 100,
                "page": 1,
                "page_size": 10,
                "total_pages": 10
            },
            "timestamp": "2026-05-01T10:30:00Z"
        }
    """
    total_pages = (total + page_size - 1) // page_size  # Ceiling division
    
    return {
        "success": True,
        "message": message,
        "data": items,
        "pagination": {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        },
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
