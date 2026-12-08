"""
Auth API: регистрация (ТЗ 5.1). Вход и выход — шаги 1.9 и 1.10.
Auth API: registration (spec 5.1). Login and logout come in steps 1.9 and 1.10.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserRead
from app.services.auth import UserAlreadyExistsError, register_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация / Register",
    responses={409: {"description": "Email или имя пользователя уже заняты"}},
)
def register(data: UserCreate, db: Session = Depends(get_db)) -> User:
    """Создаёт пользователя и профиль / Creates a user and a profile."""
    try:
        return register_user(db, data)
    except UserAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.message) from exc