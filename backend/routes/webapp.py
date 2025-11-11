# backend/routes/webapp.py
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import os

router = APIRouter()  # <-- MUHIM! app emas, router bo‘lishi kerak

templates = Jinja2Templates(directory="backend/routes/templates")

@router.get("/shop", response_class=HTMLResponse)
def open_shop(request: Request):
    api_host = os.getenv("API_HOST", "http://127.0.0.1:8000")
    bot_link = "https://t.me/IELTSSIMULATION_bot"

    return templates.TemplateResponse(
        "shop.html",
        {
            "request": request,
            "api_host": api_host,
            "bot_link": bot_link
        }
    )
