"""
Application configuration loaded from environment variables.
Uses pydantic-settings for type-safe, validated configuration.
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Resume Screening System"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = "insecure-default-secret-key-change-me"

    # Database
    POSTGRES_USER: str = "resume_admin"
    POSTGRES_PASSWORD: str = "resume_pass_123"
    POSTGRES_DB: str = "resume_screening_db"
    POSTGRES_HOST: str = "db"
    POSTGRES_PORT: int = 5432
    DATABASE_URL: str = ""

    # File storage
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_RESUME_EXTENSIONS: List[str] = [".pdf", ".docx"]

    # NLP / AI models
    SPACY_MODEL: str = "en_core_web_sm"
    SENTENCE_TRANSFORMER_MODEL: str = "all-MiniLM-L6-v2"

    # Scoring weights
    WEIGHT_SKILL_MATCH: float = 0.40
    WEIGHT_SEMANTIC_SIMILARITY: float = 0.30
    WEIGHT_EXPERIENCE_MATCH: float = 0.20
    WEIGHT_EDUCATION_MATCH: float = 0.10

    # Email / SMTP
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = "noreply@resumescreening.com"
    SMTP_USE_TLS: bool = True
    EMAIL_ENABLED: bool = False

    # FAISS
    FAISS_INDEX_PATH: str = "uploads/faiss_index"
    EMBEDDING_DIM: int = 384

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def sqlalchemy_database_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
