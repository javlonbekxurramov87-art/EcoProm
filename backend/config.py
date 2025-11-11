import os
from dotenv import load_dotenv

# 🔹 .env fayldagi o‘zgaruvchilarni yuklaymiz
load_dotenv()

# 🔹 Telegram bot sozlamalari
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "0"))

# 🔹 MongoDB Atlas ulanish manzili
MONGO_URL = os.getenv("MONGO_URL")

# 🔹 Ma’lumotlar bazasi nomi
DB_NAME = os.getenv("DB_NAME", "ecoprom_db")

# 🔹 API manzili (bot shu orqali FastAPI bilan gaplashadi)
API_HOST = os.getenv("API_HOST", "http://localhost:8000")
