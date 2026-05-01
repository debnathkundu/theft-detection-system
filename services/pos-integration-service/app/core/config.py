"""Configuration settings for POS Integration Service."""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Create a .env file in the service directory with these variables:
    
    DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/theft_detection
    JWT_SECRET_KEY=your-secret-key
    API_KEY_SALT=your-salt
    CORS_ORIGINS=http://localhost:3000,http://localhost:8000
    DEBUG=True
    """
    
    # Service Configuration
    SERVICE_NAME: str = "pos-integration-service"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://theft_user:theft_pass@localhost:5432/theft_detection"
    )
    
    # CORS
    CORS_ORIGINS: List[str] = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://localhost:8000"
    ).split(",")
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Authentication
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "change-this-in-production")
    API_KEY_SALT: str = os.getenv("API_KEY_SALT", "change-this-salt")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()
