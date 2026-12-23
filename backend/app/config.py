from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "sqlite:///./documind.db"
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-4-hydrogen"
    gemini_embedding_model: str = "gemini-embedding-001"
    cors_origins: str = "http://localhost:5173,http://localhost:3000,http://localhost:8080"
    max_upload_bytes: int = 10 * 1024 * 1024  # 10 MB

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def database_backend(self) -> str:
        url = self.database_url.lower()
        if url.startswith("postgresql") or url.startswith("postgres"):
            return "postgresql"
        return "sqlite"


@lru_cache
def get_settings() -> Settings:
    return Settings()
