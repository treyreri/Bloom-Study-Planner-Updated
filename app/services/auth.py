"""
Сервис авторизации: регистрация (ТЗ 3.1, 5.1).
Auth service: registration (spec 3.1, 5.1).
"""

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import Profile, User
from app.schemas.user import UserCreate


class UserAlreadyExistsError(Exception):
    """Email или имя пользователя уже заняты / Email or username already taken."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


def register_user(db: Session, data: UserCreate) -> User:
    """
    Создаёт пользователя и его профиль одной транзакцией.
    Creates a user and their profile in one transaction.
    """
    # Email храним в нижнем регистре / Emails are stored lowercase
    email = data.email.lower()

    # Проверки без учёта регистра: Anna и anna — одно имя
    # Case-insensitive checks: Anna and anna are the same name
    if db.scalar(select(User.id).where(func.lower(User.email) == email)):
        raise UserAlreadyExistsError("Этот email уже зарегистрирован")
    if db.scalar(select(User.id).where(func.lower(User.username) == data.username.lower())):
        raise UserAlreadyExistsError("Это имя пользователя уже занято")

    user = User(
        email=email,
        username=data.username,
        hashed_password=hash_password(data.password),
    )
    # Профиль создаётся вместе с пользователем (ТЗ 5.1)
    # The profile is created together with the user (spec 5.1)
    user.profile = Profile()
    db.add(user)

    try:
        db.commit()
    except IntegrityError as exc:
        # Два одновременных запроса с одним email: ловим ограничение БД
        # Two simultaneous requests with the same email: the DB constraint catches it
        db.rollback()
        raise UserAlreadyExistsError("Email или имя пользователя уже заняты") from exc

    # Подгружаем created_at, который заполнила база / Load DB-generated created_at
    db.refresh(user)
    return user