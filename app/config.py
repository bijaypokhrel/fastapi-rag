from pydantic import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    OPENAI_API_KEY: str
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    LLM_MODEL: str = "gpt-4o-mini"
    QDRANT_URL: Optional[str] = None
    QDRANT_API_KEY: Optional[str] = None
    DATABASE_URL: str = "sqlite:///./metadata.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 50

    class Config:
        env_file = ".env"

settings = Settings()
