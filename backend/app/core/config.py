"""Application configuration, loaded from environment variables / .env (SEC-004)."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/core/config.py -> parents: core, app, backend
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
DEFAULT_DATABASE_URL = f"sqlite:///{(DATA_DIR / 'knowflow.db').as_posix()}"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"), env_file_encoding="utf-8", extra="ignore"
    )

    DATABASE_URL: str = DEFAULT_DATABASE_URL
    JWT_SECRET_KEY: str = "changeme-local-dev-secret"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    CORS_ALLOWED_ORIGIN: str = "http://localhost:5173"
    AI_SIMILARITY_THRESHOLD: float = 0.15
    LLM_ENABLED: bool = False
    LLM_API_KEY: str | None = None


settings = Settings()
