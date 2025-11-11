from fastapi import APIRouter, HTTPException
from bson import ObjectId
from backend.database import db

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)

@router.post("/")
def create_product(product: dict):
    try:
        result = db["products"].insert_one(product)
        return {"message": "✅ Mahsulot qo‘shildi!", "id": str(result.inserted_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
def get_products():
    try:
        products = list(db["products"].find())
        for p in products:
            p["_id"] = str(p["_id"])
        return products
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{product_id}")
def delete_product(product_id: str):
    try:
        result = db["products"].delete_one({"_id": ObjectId(product_id)})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="❌ Mahsulot topilmadi.")
        return {"message": "🗑 Mahsulot muvaffaqiyatli o‘chirildi!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
