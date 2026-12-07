"""Configurações da aplicação carregadas via variáveis de ambiente."""

from pathlib import Path
from functools import lru_cache
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parents[2]
_ROOT_DIR = _BACKEND_DIR.parent


def _normalize_database_url(raw_url: str | None) -> str:
    """Normaliza DATABASE_URL para PostgreSQL (psycopg) ou retorna SQLite local por padrão."""
    if not raw_url or not raw_url.strip():
        return "sqlite:///./g10_favelas.db"
    url = raw_url.strip()
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://"):]
    elif url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


class Settings(BaseSettings):
    """Parâmetros globais do sistema G10 Favelas."""

    model_config = SettingsConfigDict(
        env_file=(str(_ROOT_DIR / ".env"), str(_BACKEND_DIR / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "G10 Favelas — Gestão e Rastreabilidade de Demandas"
    app_env: str = "development"
    database_url: str = "sqlite:///./g10_favelas.db"

    jwt_secret_key: str = "g10-favelas-dev-secret-key-trocar-em-producao-2026"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    rate_limit_max_failures: int = 5
    rate_limit_window_seconds: int = 900

    @field_validator("database_url", mode="before")
    @classmethod
    def validate_database_url(cls, value: str | None) -> str:
        return _normalize_database_url(value)

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    """Retorna instância singleton em cache das configurações."""
    return Settings()


settings = get_settings()
