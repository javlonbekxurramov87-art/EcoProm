from fastapi import FastAPI
from backend.routes import products, orders
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import products, orders, webapp  # 🔥 yangi qo‘shildi
from backend.routes import web
from backend.routes import products, orders, web
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from backend.routes import upload  # yangi qo‘shilgan fayl

app = FastAPI(title="Ecoprom API")

# CORS ruxsat berish
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routerni ulaymiz
app.include_router(products.router, prefix="/products", tags=["Products"])
app.include_router(orders.router, prefix="/orders", tags=["Orders"])
app.include_router(products.router, prefix="/products", tags=["Products"])
app.include_router(orders.router, prefix="/orders", tags=["Orders"])
app.include_router(webapp.router, tags=["WebApp"])  
app.include_router(web.router, tags=["Web"])
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(web.router)
app.mount("/static", StaticFiles(directory="backend/static"), name="static")

app.include_router(upload.router, prefix="/upload", tags=["Upload"])


@app.get("/")
def root():
    return {"message": "Ecoprom API ishga tushdi!"}
