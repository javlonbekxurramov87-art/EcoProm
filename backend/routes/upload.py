from fastapi import APIRouter, UploadFile, File
import os
from datetime import datetime

router = APIRouter()

UPLOAD_DIR = "backend/static/images"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    try:
        file_ext = file.filename.split(".")[-1]
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}.{file_ext}"
        filepath = os.path.join(UPLOAD_DIR, filename)

        with open(filepath, "wb") as f:
            f.write(await file.read())

        file_url = f"https://uniflagellate-menseless-tama.ngrok-free.dev/static/images/{filename}"
        return {"url": file_url}
    except Exception as e:
        return {"error": str(e)}
