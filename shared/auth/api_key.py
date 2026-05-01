"""
API Key authentication for service-to-service communication.

Use this for authenticating external services (POS systems, admin dashboard)
that need to call your APIs.
"""

from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader
import os
import hashlib

# API Key header configuration
API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# Valid API keys (in production, store in database or secrets manager)
VALID_API_KEYS = set(
    os.getenv("VALID_API_KEYS", "dev-api-key-12345,prod-api-key-67890").split(",")
)


def hash_api_key(api_key: str) -> str:
    """
    Hash API key for secure comparison.
    
    Args:
        api_key: Plain text API key
        
    Returns:
        Hashed API key
    """
    salt = os.getenv("API_KEY_SALT", "default-salt-change-in-production")
    return hashlib.sha256(f"{api_key}{salt}".encode()).hexdigest()


async def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    """
    Dependency to verify API key in request header.
    
    Usage in FastAPI endpoints:
        @app.get("/protected")
        async def protected_route(api_key: str = Depends(verify_api_key)):
            return {"message": "Access granted"}
    
    Args:
        api_key: API key from request header
        
    Returns:
        Verified API key
        
    Raises:
        HTTPException: If API key is missing or invalid
    """
    if api_key is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key missing. Include 'X-API-Key' header."
        )
    
    if api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key"
        )
    
    return api_key


# For backward compatibility
APIKeyHeader = api_key_header
