"""Application configuration via pydantic-settings."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """All configuration loaded from environment variables / .env file."""

    # Groq (primary LLM provider)
    GROQ_API_KEY: str = ""
    GROQ_CHAT_MODEL: str = "llama-3.1-70b-versatile"

    # RAG tuning
    SIMILARITY_THRESHOLD: float = 0.35
    RETRIEVAL_TOP_K: int = 15

    # ChromaDB
    CHROMA_PERSIST_DIR: str = "./data/chroma"
    CHROMA_COLLECTION_NAME: str = "policy_chunks"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/county_benefits.db"

    # Auth
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 480  # 8 hours

    # CORS
    FRONTEND_URL: str = "http://localhost:5173"

    # Logging
    LOG_LEVEL: str = "INFO"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


@lru_cache()
def get_settings() -> Settings:
    return Settings()
