"""
HTML-страницы сайта (ТЗ 6.1, 6.2).
Website HTML pages (spec 6.1, 6.2).
"""

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

# pages.py → web → routers → app
APP_DIR = Path(__file__).resolve().parents[2]

templates = Jinja2Templates(directory=APP_DIR / "templates")

# HTML-страницы не показываем в Swagger / HTML pages are hidden from Swagger
router = APIRouter(include_in_schema=False)


@router.get("/", response_class=HTMLResponse)
def landing(request: Request) -> HTMLResponse:
    """Лендинг (ТЗ 6.2.1) / Landing page (spec 6.2.1)."""
    return templates.TemplateResponse(request, "pages/landing.html")


@router.get("/register/", response_class=HTMLResponse)
def register_page(request: Request) -> HTMLResponse:
    """Страница регистрации / Registration page."""
    return templates.TemplateResponse(request, "pages/register.html")