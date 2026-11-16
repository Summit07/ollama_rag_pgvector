import os
from pathlib import Path
from typing import Optional

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
    HAS_PYDANTIC_SETTINGS = True
except ImportError:
    HAS_PYDANTIC_SETTINGS = False

    class SettingsConfigDict(dict):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)

    class BaseSettings:
        def __init__(self, **kwargs):
            # Load default class attributes and check os.environ
            for key, default_val in self.__class__.__dict__.items():
                if not key.startswith("_") and not callable(default_val):
                    env_val = os.getenv(key)
                    if env_val is not None:
                        if isinstance(default_val, bool):
                            setattr(self, key, env_val.lower() in ("true", "1", "yes"))
                        elif isinstance(default_val, int):
                            try:
                                setattr(self, key, int(env_val))
                            except ValueError:
                                setattr(self, key, default_val)
                        elif isinstance(default_val, float):
                            try:
                                setattr(self, key, float(env_val))
                            except ValueError:
                                setattr(self, key, default_val)
                        else:
                            setattr(self, key, env_val)
                    else:
                        setattr(self, key, default_val)


class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "FastAPI RAG App"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "local"
    DEBUG: bool = True
    API_PREFIX: str = "/api"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # PostgreSQL Database Settings (pgvector)
    DB_CONNECTION: str = "pgsql"
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 5433  # default mapped port in docker-compose.yml
    DB_DATABASE: str = "rag_app"
    DB_USERNAME: str = "root"
    DB_PASSWORD: str = "secret"
    DATABASE_URL: Optional[str] = None

    # Ollama Settings
    OLLAMA_URL: str = "http://localhost:11434"
    OLLAMA_API_KEY: str = ""
    OLLAMA_EMBED_MODEL: str = "embeddinggemma-2:270m"
    OLLAMA_TEXT_MODEL: str = "qwen3.5:4b"
    EMBEDDING_DIMENSIONS: int = 768
    OLLAMA_TIMEOUT_SECONDS: float = 120.0

    # RAG Retrieval Settings
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    SIMILARITY_THRESHOLD: float = 0.4
    MAX_RETRIEVED_CHUNKS: int = 5
    MAX_UPLOAD_SIZE_MB: int = 10

    if HAS_PYDANTIC_SETTINGS:
        _backend_dir = Path(__file__).resolve().parent.parent.parent
        model_config = SettingsConfigDict(
            env_file=(
                str(_backend_dir / ".env"),
                ".env",
                "../.env",
                "backend/.env",
            ),
            env_file_encoding="utf-8",
            extra="ignore",
        )

    def get_database_url(self) -> str:
        """Returns the PostgreSQL connection string."""
        if self.DATABASE_URL:
            url = self.DATABASE_URL
            if url.startswith("postgres://"):
                url = url.replace("postgres://", "postgresql+psycopg2://", 1)
            elif url.startswith("postgresql://") and not url.startswith("postgresql+"):
                url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
            return url
        return (
            f"postgresql+psycopg2://{self.DB_USERNAME}:{self.DB_PASSWORD}@"
            f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_DATABASE}"
        )


settings = Settings()
