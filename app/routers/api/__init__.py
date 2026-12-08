"""
Все API-роутеры под общим префиксом /api/v1 (ТЗ 5).
All API routers under the common /api/v1 prefix (spec 5).
"""

from fastapi import APIRouter

from app.routers.api import auth

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)