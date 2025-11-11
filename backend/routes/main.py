from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
from datetime import datetime
import requests
import os
from dotenv import load_dotenv

# .env fayldan o‘qish
load_dotenv()

# Telegram ma'lumotlari
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")  # kanal yoki admin ID
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_FILE = os.path.join(BASE_DIR, "orders.xlsx")

app = FastAPI()

# 🔓 Frontend (shop.html) bilan ishlash uchun CORS ruxsati
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # istasangiz ["https://sizning-ngrok-linkingiz.ngrok-free.app"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class OrderItem(BaseModel):
    name: str
    qty: int
    price: int

class Order(BaseModel):
    items: list[OrderItem]
    total: int
    date: str | None = None

@app.post("/orders/")
async def receive_order(order: Order, request: Request):
    user_ip = request.client.host
    order.date = order.date or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 🧾 Xabar tayyorlash
    items_text = "\n".join([f"- {i.name} ({i.qty} dona)" for i in order.items])
    msg = (
        f"🧱 *Yangi buyurtma!*\n\n"
        f"{items_text}\n\n"
        f"💰 *Jami:* {order.total:,} so'm\n"
        f"📅 *Sana:* {order.date}\n"
        f"🌐 IP: {user_ip}"
    )

    # 📩 Telegramga yuborish (Admin va Kanalga)
    requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        data={"chat_id": ADMIN_CHAT_ID, "text": msg, "parse_mode": "Markdown"},
    )

    # 🧾 Excel faylga yozish
    df = pd.DataFrame([
        {
            "Sana": order.date,
            "Mahsulotlar": ", ".join([f"{i.name} ({i.qty} dona)" for i in order.items]),
            "Jami (so'm)": order.total,
            "IP": user_ip,
        }
    ])

    if os.path.exists(EXCEL_FILE):
        old = pd.read_excel(EXCEL_FILE)
        df = pd.concat([old, df], ignore_index=True)

    df.to_excel(EXCEL_FILE, index=False)

    return {"status": "ok", "message": "✅ Buyurtma saqlandi va yuborildi"}
