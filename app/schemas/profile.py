"""
Схемы профиля (ТЗ 3.1). PATCH-схема добавится на шаге 1.11.
Profile schemas (spec 3.1). The PATCH schema is added in step 1.11.
"""

from pydantic import BaseModel, ConfigDict

from app.models.user import AccentColor


class ProfileRead(BaseModel):
    """Профиль в ответах API / Profile in API responses."""

    model_config = ConfigDict(from_attributes=True)

    avatar: str | None
    accent_color: AccentColor
    semester_goal: str | None