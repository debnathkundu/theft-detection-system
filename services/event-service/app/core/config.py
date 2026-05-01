"""Configuration settings for Event Service."""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """
    Application settings.
    
    TODO: Review these settings - they're similar to other services.
    You might need to add service-specific settings later.
    """
    
    # Service Configuration
    SERVICE_NAME: str = "event-service"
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


settings = Settings()
