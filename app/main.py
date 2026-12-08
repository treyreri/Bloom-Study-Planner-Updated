"""
Точка входа приложения Bloom.
Bloom application entry point.

Здесь создаётся объект FastAPI и подключаются статика и роутеры (ТЗ, раздел 8).
The FastAPI instance is created here; static files and routers are attached (spec, section 8).
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers.api import api_router
from app.routers.web import pages

APP_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Bloom API",
    description="Планер для учёбы: план на месяц, задачи, привычки, сад и Starlight Valley.",
    version="0.1.0",
)

# CSS, JS, шрифты, картинки / CSS, JS, fonts, images
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")

# REST API /api/v1/... / REST API
app.include_router(api_router)

# HTML-страницы / HTML pages
app.include_router(pages.router)


@app.get(
    "/health",
    tags=["system"],
    summary="Проверка работы сервера / Health check",
    response_model=dict[str, str],
)
def health() -> dict[str, str]:
    """Возвращает статус сервера / Returns server status."""
    return {"status": "ok"}