from pydantic import BaseModel, Field
from typing import Optional
from bson import ObjectId

# Helper for ObjectId
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

class ProductIn(BaseModel):
    name: str
    price: float
    desc: Optional[str] = ""
    img: Optional[str] = ""

class ProductOut(ProductIn):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")

    class Config:
        json_encoders = {ObjectId: str}
        allow_population_by_field_name = True

class OrderIn(BaseModel):
    product_id: str
    name: str
    phone: str
    note: Optional[str] = ""

class OrderOut(OrderIn):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    status: str = "new"

    class Config:
        json_encoders = {ObjectId: str}
        allow_population_by_field_name = True
