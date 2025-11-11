from fastapi import APIRouter, HTTPException
from backend.database import db
from datetime import datetime
import pandas as pd
import os
import requests
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)

# 🧾 Buyurtma yaratish
@router.post("/")
def create_order(order: dict):
    try:
        # Saqlash MongoDB ga
        order["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        result = db["orders"].insert_one(order)
        order["_id"] = str(result.inserted_id)

        # 🟢 Excel faylga yozish
        save_to_excel(order)

        # 🟢 Telegramga xabar yuborish
        send_telegram_notifications(order)

        return {"message": "✅ Buyurtma muvaffaqiyatli qabul qilindi!", "id": order["_id"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 🧠 Excel faylga yozish funksiyasi
def save_to_excel(order):
    file_path = "orders.xlsx"

    # eski faylni ochish yoki yangi yaratish
    if os.path.exists(file_path):
        df = pd.read_excel(file_path)
    else:
        df = pd.DataFrame(columns=["Ism", "Telefon", "Mahsulotlar", "Jami narx", "Vaqt"])

    # yangi qator
    new_row = {
        "Ism": order.get("name", "Noma’lum"),
        "Telefon": order.get("phone", ""),
        "Mahsulotlar": order.get("products", ""),
        "Jami narx": order.get("total", ""),
        "Vaqt": order["created_at"]
    }

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_excel(file_path, index=False)


# 📲 Telegram orqali xabar yuborish
def send_telegram_notifications(order):
    if not BOT_TOKEN or not ADMIN_CHAT_ID:
        return

    products = order.get("products", [])
    items_text = "\n".join([f"• {p['title']} ({p['qty']} dona) — {p['price']:,} so‘m" for p in products])

    text_user = f"✅ *Buyurtmangiz qabul qilindi!*\n\n🧾 Mahsulotlar:\n{items_text}\n\nJami: *{order.get('total'):,} so‘m*\n\nRahmat!"
    text_admin = f"📦 *Yangi buyurtma!*\n\n👤 Ism: {order.get('name')}\n📞 Telefon: {order.get('phone')}\n\n🧾 Mahsulotlar:\n{items_text}\n\n💰 Jami: *{order.get('total'):,} so‘m*\n🕒 {order['created_at']}"

    # foydalanuvchiga yuborish
    if "chat_id" in order:
        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={
            "chat_id": order["chat_id"],
            "text": text_user,
            "parse_mode": "Markdown"
        })

    # adminga yuborish
    requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={
        "chat_id": ADMIN_CHAT_ID,
        "text": text_admin,
        "parse_mode": "Markdown"
    })
