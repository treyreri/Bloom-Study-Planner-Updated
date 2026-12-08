"""
Подключение к PostgreSQL через SQLAlchemy 2.0 (ТЗ, разделы 4 и 5.10).
PostgreSQL connection via SQLAlchemy 2.0 (spec, sections 4 and 5.10).
"""

from collections.abc import Generator

from sqlalchemy import MetaData, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

# Единые имена для индексов и ограничений: Alembic сможет их надёжно
# находить, менять и удалять в миграциях.
# Consistent constraint names so Alembic can reliably alter/drop them.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

# pool_pre_ping проверяет соединение перед использованием
# (если контейнер перезапускался, «мёртвое» соединение заменится новым).
# pool_pre_ping checks connections before use (replaces stale ones).
engine = create_engine(settings.database_url, pool_pre_ping=True)

# Фабрика сессий / Session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    # Объекты остаются доступными после commit — удобно для response_model
    # Objects stay readable after commit — handy for response_model
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Базовый класс всех моделей / Base class for all models."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def get_db() -> Generator[Session, None, None]:
    """
    Зависимость FastAPI: одна сессия на запрос, закрывается после ответа.
    FastAPI dependency: one session per request, closed after the response.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()