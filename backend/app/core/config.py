"""Application settings.

All secrets come from environment variables (prefix ``DALA_``) or a local ``.env``
file that is never committed. ``secret_key`` and ``admin_api_key`` have no defaults
on purpose: the app refuses to start without them.
"""
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env", env_prefix="DALA_", extra="ignore"
    )

    app_name: str = "DALA Coffee API"
    database_url: str = f"sqlite:///{BACKEND_DIR / 'dala.db'}"
    db_echo: bool = False

    secret_key: str = Field(min_length=32)
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = Field(default=60, ge=5, le=24 * 60)
    password_iterations: int = Field(default=600_000, ge=1_000)

    admin_api_key: str = Field(min_length=16)

    login_max_attempts: int = 5
    login_lock_minutes: int = 15

    cors_origins: list[str] = ["http://localhost:8000", "http://127.0.0.1:8000"]
    frontend_dir: Path = BACKEND_DIR.parent / "dala-coffee"


@lru_cache
def get_settings() -> Settings:
    return Settings()
