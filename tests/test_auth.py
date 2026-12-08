"""
Тесты регистрации (ТЗ 5.1, 7).
Registration tests (spec 5.1, 7).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.models.user import AccentColor, User

REGISTER_URL = "/api/v1/auth/register"

VALID_USER = {
    "email": "anna@example.com",
    "username": "anna",
    "password": "bloom-2026",
}


def test_register_creates_user_and_profile(client: TestClient, db_session: Session) -> None:
    """Регистрация создаёт User + Profile и не возвращает пароль / Creates user + profile."""
    response = client.post(REGISTER_URL, json=VALID_USER)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "anna@example.com"
    assert body["username"] == "anna"
    assert body["profile"]["accent_color"] == "pink"
    assert "password" not in body
    assert "hashed_password" not in body

    user = db_session.scalar(select(User).where(User.email == "anna@example.com"))
    assert user is not None
    assert user.profile is not None
    assert user.profile.accent_color == AccentColor.PINK
    assert user.is_admin is False
    # В базе хеш, а не пароль / The DB stores a hash, not the password
    assert user.hashed_password != VALID_USER["password"]
    assert verify_password(VALID_USER["password"], user.hashed_password)


def test_register_email_is_lowercased(client: TestClient) -> None:
    """Email сохраняется в нижнем регистре / Email is stored lowercase."""
    response = client.post(REGISTER_URL, json={**VALID_USER, "email": "Anna@Example.COM"})

    assert response.status_code == 201
    assert response.json()["email"] == "anna@example.com"


def test_register_duplicate_email_returns_409(client: TestClient) -> None:
    """Повторный email (в любом регистре) → 409 / Duplicate email → 409."""
    client.post(REGISTER_URL, json=VALID_USER)
    response = client.post(
        REGISTER_URL, json={**VALID_USER, "email": "ANNA@example.com", "username": "anna2"}
    )

    assert response.status_code == 409
    assert "email" in response.json()["detail"]


def test_register_duplicate_username_returns_409(client: TestClient) -> None:
    """Повторное имя (в любом регистре) → 409 / Duplicate username → 409."""
    client.post(REGISTER_URL, json=VALID_USER)
    response = client.post(
        REGISTER_URL, json={**VALID_USER, "email": "other@example.com", "username": "ANNA"}
    )

    assert response.status_code == 409
    assert "имя" in response.json()["detail"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("email", "not-an-email"),
        ("username", "an"),               # короче 3 символов / shorter than 3
        ("username", "анна"),             # не латиница / not Latin
        ("username", "anna smith"),       # пробел / contains a space
        ("password", "short"),            # короче 8 / shorter than 8
        ("password", "пароль" * 7),       # 42 символа, но 84 байта / 42 chars but 84 bytes
    ],
)
def test_register_invalid_data_returns_422(client: TestClient, field: str, value: str) -> None:
    """Неверные данные → 422 с указанием поля / Invalid data → 422 naming the field."""
    response = client.post(REGISTER_URL, json={**VALID_USER, field: value})

    assert response.status_code == 422
    error_fields = [error["loc"][-1] for error in response.json()["detail"]]
    assert field in error_fields


def test_register_page_renders(client: TestClient) -> None:
    """Страница регистрации открывается / Registration page renders."""
    response = client.get("/register/")

    assert response.status_code == 200
    assert "register-form" in response.text