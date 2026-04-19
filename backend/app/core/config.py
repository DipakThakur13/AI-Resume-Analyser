from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = (BASE_DIR / "data" / "resume_analyzer.db").resolve()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    app_name: str = "AI Resume Analyzer"
    api_prefix: str = "/api/v1"
    database_url: str = Field(default=f"sqlite:///{DEFAULT_DB_PATH.as_posix()}", alias="DATABASE_URL")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-5.4-mini", alias="OPENAI_MODEL")
    embedding_model: str = Field(default="text-embedding-3-small", alias="EMBEDDING_MODEL")
    max_upload_size_mb: int = Field(default=10, alias="MAX_UPLOAD_SIZE_MB")
    allowed_extensions_raw: str = Field(default=".pdf,.doc,.docx", alias="ALLOWED_EXTENSIONS")
    cors_origins_raw: str = Field(default="http://localhost:5173", alias="CORS_ORIGINS")
    uploads_dir: Path = BASE_DIR / "uploads"

    @property
    def allowed_extensions(self) -> list[str]:
        return [item.strip().lower() for item in self.allowed_extensions_raw.split(",") if item.strip()]

    @property
    def cors_origins(self) -> list[str]:
        return [item.strip() for item in self.cors_origins_raw.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    DEFAULT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return settings
