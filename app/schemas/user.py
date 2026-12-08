"""
Схемы пользователя: регистрация и ответ (ТЗ 5.1).
User schemas: registration input and response (spec 5.1).
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.schemas.profile import ProfileRead

# Латиница, цифры, точка, подчёркивание, дефис / Latin letters, digits, . _ -
USERNAME_PATTERN = r"^[A-Za-z0-9_.\-]+$"

# bcrypt использует только первые 72 байта / bcrypt only uses the first 72 bytes
PASSWORD_MAX_BYTES = 72


class UserCreate(BaseModel):
    """Данные для регистрации / Registration data."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "email": "student@example.com",
                    "username": "student",
                    "password": "bloom-2026",
                }
            ]
        }
    )

    email: EmailStr
    username: str = Field(min_length=3, max_length=50, pattern=USERNAME_PATTERN)
    password: str = Field(min_length=8, max_length=PASSWORD_MAX_BYTES)

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, value: str) -> str:
        """Пароль не длиннее 72 байт / Password must fit in 72 bytes."""
        if len(value.encode("utf-8")) > PASSWORD_MAX_BYTES:
            raise ValueError("Пароль слишком длинный: не больше 72 байт")
        return value


class UserRead(BaseModel):
    """Пользователь в ответах API, без пароля / User in API responses, no password."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    username: str
    created_at: datetime
    profile: ProfileRead