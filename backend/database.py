import os
from dotenv import load_dotenv
from pymongo import MongoClient

# .env fayldan o'qish
load_dotenv()

MONGO_URL = os.getenv("MONGO_URL")
DB_NAME = os.getenv("DB_NAME")

if not MONGO_URL or not DB_NAME:
    raise Exception("❌ MONGO_URL yoki DB_NAME .env faylda topilmadi")

# MongoDB ulanish
client = MongoClient(MONGO_URL)
db = client[DB_NAME]

print(f"✅ MongoDB ulanib ishlayapti: {DB_NAME}")
