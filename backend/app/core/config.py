"""Configuration lue depuis les variables d'environnement (aucun secret dans le code)."""
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(ROOT / ".env", ".env"), extra="ignore")

    database_url: str
    secret_key: str = Field(min_length=32)
    access_token_minutes: int = 60
    cookie_secure: bool = False  # mettre True derrière HTTPS
    max_upload_bytes: int = 5 * 1024 * 1024
    max_import_rows: int = 50_000
    login_max_failures: int = 5
    login_window_seconds: int = 60
    data_dir: Path = ROOT / "data"
    enable_docs: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
