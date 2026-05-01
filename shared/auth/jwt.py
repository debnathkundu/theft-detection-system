"""
JWT token authentication for user sessions.

Use this for authenticating admin users, dashboard users, or any
user-facing interfaces that require login.
"""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os

# JWT Configuration
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-this-secret-key-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRATION_MINUTES", "30"))

# Bearer token authentication
security = HTTPBearer()


def create_jwt_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT token with payload data.
    
    Args:
        data: Dictionary with claims to encode (e.g., {"sub": "user_id", "role": "admin"})
        expires_delta: Token expiration time (default: 30 minutes)
        
    Returns:
        Encoded JWT token string
        
    Example:
        token = create_jwt_token({"sub": "user123", "role": "admin"})
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return encoded_jwt


async def verify_jwt_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """
    Dependency to verify JWT token from Authorization header.
    
    Usage in FastAPI endpoints:
        @app.get("/admin/dashboard")
        async def dashboard(token_data: dict = Depends(verify_jwt_token)):
            user_id = token_data["sub"]
            return {"message": f"Welcome {user_id}"}
    
    Args:
        credentials: Bearer token from Authorization header
        
    Returns:
        Decoded token payload as dictionary
        
    Raises:
        HTTPException: If token is invalid or expired
    """
    token = credentials.credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        
        if user_id is None:
            raise credentials_exception
            
        return payload
        
    except JWTError:
        raise credentials_exception


def decode_token(token: str) -> Optional[dict]:
    """
    Decode JWT token without FastAPI dependency (for testing or background tasks).
    
    Args:
        token: JWT token string
        
    Returns:
        Decoded payload or None if invalid
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
