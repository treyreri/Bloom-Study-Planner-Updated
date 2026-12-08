"""
Все модели импортируются здесь, чтобы Alembic видел их таблицы
в Base.metadata при автогенерации миграций.
All models are imported here so Alembic sees their tables
in Base.metadata during autogenerate.
"""

from app.models.user import AccentColor, Profile, User

__all__ = ["AccentColor", "Profile", "User"]