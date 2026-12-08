"""
Настройка окружения Alembic для Bloom.
Alembic environment configuration for Bloom.

Адрес базы берётся из .env через settings, модели — из app.models.
The database URL comes from .env via settings; models come from app.models.
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

import app.models  # noqa: F401  — регистрирует модели в Base.metadata / registers models
from app.core.config import settings
from app.core.database import Base

# Объект конфигурации из alembic.ini / Config object from alembic.ini
config = context.config

# Логирование из alembic.ini / Logging setup from alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Описание всех таблиц для автогенерации / Table metadata for autogenerate
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    Офлайн-режим: генерирует SQL без подключения к базе.
    Offline mode: emits SQL without connecting to the database.
    """
    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Обычный режим: подключается к базе и применяет миграции.
    Online mode: connects to the database and applies migrations.
    """
    connectable = create_engine(settings.database_url, poolclass=pool.NullPool)

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # Замечать изменение типа колонки / Detect column type changes
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()