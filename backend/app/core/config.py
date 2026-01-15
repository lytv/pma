"""Application configuration and settings."""
import os
from pathlib import Path
from typing import Any, List
from dotenv import load_dotenv
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "PM Agent"
    ENVIRONMENT: str = Field(default="development", validation_alias="ENVIRONMENT")
    DEBUG: bool = Field(default=True, validation_alias="DEBUG")
    LOG_LEVEL: str = Field(default="INFO", validation_alias="LOG_LEVEL")

    # API Keys
    ANTHROPIC_API_KEY: str = Field(default="", validation_alias="ANTHROPIC_API_KEY")
    OPENAI_API_KEY: str = Field(default="", validation_alias="OPENAI_API_KEY")

    # Database
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://user:password@localhost:5432/pm_agent",
        validation_alias="DATABASE_URL"
    )
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        validation_alias="REDIS_URL"
    )

    # Vector Database
    FAISS_INDEX_PATH: str = Field(
        default="./data/faiss_index",
        validation_alias="FAISS_INDEX_PATH"
    )
    QDRANT_URL: str = Field(
        default="http://localhost:6333",
        validation_alias="QDRANT_URL"
    )
    QDRANT_API_KEY: str = Field(default="", validation_alias="QDRANT_API_KEY")

    # CORS
    BACKEND_CORS_ORIGINS: Any = Field(
        default='["http://localhost:3000", "http://localhost:3001"]',
        validation_alias="BACKEND_CORS_ORIGINS"
    )

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(
        default=60,
        validation_alias="RATE_LIMIT_PER_MINUTE"
    )
    RATE_LIMIT_BURST: int = Field(
        default=10,
        validation_alias="RATE_LIMIT_BURST"
    )

    # Session
    SECRET_KEY: str = Field(
        default="change-this-secret-key-in-production",
        validation_alias="SECRET_KEY"
    )

    @model_validator(mode='after')
    def parse_cors_origins(self):
        """Parse CORS origins from JSON string or comma-separated string."""
        if isinstance(self.BACKEND_CORS_ORIGINS, list):
            return self
        if isinstance(self.BACKEND_CORS_ORIGINS, str):
            import json
            try:
                self.BACKEND_CORS_ORIGINS = json.loads(self.BACKEND_CORS_ORIGINS)
            except json.JSONDecodeError:
                # If not valid JSON, try to split by comma
                self.BACKEND_CORS_ORIGINS = [origin.strip() for origin in self.BACKEND_CORS_ORIGINS.split(',')]
        return self

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


def get_settings() -> Settings:
    """Get application settings."""
    return Settings()


# Global settings instance
settings = get_settings()
