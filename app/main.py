"""
Точка входа приложения Bloom.
Bloom application entry point.

Здесь создаётся объект FastAPI. Позже сюда подключатся роутеры API,
HTML-страницы, статика, папка media и админка SQLAdmin (ТЗ, раздел 8).
The FastAPI instance is created here. API routers, web pages, static files,
media and SQLAdmin will be attached here later (spec, section 8).
"""

from fastapi import FastAPI

app = FastAPI(
    title="Bloom API",
    description="Планер для учёбы: план на месяц, задачи, привычки, сад и Starlight Valley.",
    version="0.1.0",
)


@app.get(
    "/health",
    tags=["system"],
    summary="Проверка работы сервера / Health check",
    response_model=dict[str, str],
)
def health() -> dict[str, str]:
    """Возвращает статус сервера / Returns server status."""
    return {"status": "ok"}