from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from backend.database import db

router = APIRouter(prefix="/shop", tags=["Shop"])
templates = Jinja2Templates(directory="backend/templates")

@router.get("/", response_class=HTMLResponse)
def show_shop(request: Request):
    products = list(db["products"].find())
    return templates.TemplateResponse("shop.html", {"request": request, "products": products})
