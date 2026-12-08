"""
Общие фикстуры тестов (ТЗ 7): отдельная база bloom_test,
таблицы пересоздаются, данные очищаются после каждого теста.
Shared test fixtures (spec 7): separate bloom_test database,
tables are recreated, data is wiped after every test.
"""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app import models  # noqa: F401 — регистрирует модели в Base.metadata / registers models
from app.core.config import settings
from app.core.database import Base, get_db
from app.main import app

# Защита: тесты никогда не должны трогать рабочую базу
# Safety: tests must never touch the development database
if settings.test_database_url == settings.database_url:
    raise RuntimeError("TEST_DATABASE_URL совпадает с DATABASE_URL — тесты остановлены")

test_engine = create_engine(settings.test_database_url, pool_pre_ping=True)
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)


@pytest.fixture(scope="session", autouse=True)
def create_test_schema() -> Generator[None, None, None]:
    """Пересоздаёт таблицы один раз на запуск / Recreates tables once per run."""
    Base.metadata.drop_all(test_engine)
    Base.metadata.create_all(test_engine)
    yield
    Base.metadata.drop_all(test_engine)
    test_engine.dispose()


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    """Сессия тестовой БД; после теста все таблицы очищаются / Test DB session; tables wiped after."""
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        table_names = ", ".join(f'"{table.name}"' for table in Base.metadata.sorted_tables)
        with test_engine.begin() as connection:
            connection.execute(text(f"TRUNCATE {table_names} RESTART IDENTITY CASCADE"))


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """HTTP-клиент, работающий с тестовой БД / HTTP client bound to the test DB."""

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()