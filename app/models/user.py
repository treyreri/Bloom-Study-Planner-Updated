"""
Модели пользователя и профиля (ТЗ 3.1, раздел 4 — users).
User and profile models (spec 3.1, section 4 — users).
"""

import enum
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, false, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AccentColor(enum.StrEnum):
    """Любимый цвет-акцент профиля / Profile accent color."""

    PINK = "pink"          # розовый
    LAVENDER = "lavender"  # лавандовый
    PEACH = "peach"        # персиковый


class User(Base):
    """Аккаунт пользователя / User account."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    # Храним только хеш, не пароль / Only the hash is stored, never the password
    hashed_password: Mapped[str] = mapped_column(String(255))
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # 1:1 — у каждого пользователя ровно один профиль
    # 1:1 — every user has exactly one profile
    profile: Mapped["Profile"] = relationship(
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"


class Profile(Base):
    """Профиль пользователя / User profile."""

    __tablename__ = "profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    # unique=True делает связь «один к одному» / unique=True makes the link one-to-one
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True
    )
    # Путь к файлу аватара в media/ / Avatar file path inside media/
    avatar: Mapped[str | None] = mapped_column(String(255))
    accent_color: Mapped[AccentColor] = mapped_column(
        # native_enum=False → обычный VARCHAR: проще менять список в миграциях
        # native_enum=False → plain VARCHAR: easier to change values later
        Enum(
            AccentColor,
            native_enum=False,
            length=16,
            values_callable=lambda e: [m.value for m in e],
        ),
        default=AccentColor.PINK,
        server_default=AccentColor.PINK.value,
    )
    semester_goal: Mapped[str | None] = mapped_column(String(255))
    # Для Gentle Reset (3.22); на streak активности не влияет
    # Used by Gentle Reset (3.22); does not affect the activity streak
    last_active_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    user: Mapped["User"] = relationship(back_populates="profile")

    def __repr__(self) -> str:
        return f"<Profile user_id={self.user_id} accent={self.accent_color}>"