"""
Настройки приложения из файла .env (ТЗ, раздел 7).
Application settings loaded from the .env file (spec, section 7).
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Корень проекта: app/core/config.py → три уровня вверх
# Project root: app/core/config.py → three levels up
BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Все настройки Bloom / All Bloom settings."""

    model_config = SettingsConfigDict(
        # Абсолютный путь: .env найдётся, откуда бы ни запускали команду
        # Absolute path: .env is found regardless of the working directory
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # База данных: рабочая и тестовая / Database: development and test
    database_url: str
    test_database_url: str

    # JWT: секретный ключ и срок жизни токена / JWT: secret key and token lifetime
    secret_key: str = Field(min_length=8)
    access_token_expire_minutes: int = Field(default=60, gt=0)

    # Gentle Reset: перерыв в днях (ТЗ 3.22) / Gentle Reset: break length in days
    reset_after_days: int = Field(default=7, gt=0)


@lru_cache
def get_settings() -> Settings:
    """Читает .env один раз и кэширует результат / Reads .env once and caches it."""
    return Settings()


settings = get_settings()