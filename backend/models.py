from typing import Optional

from pydantic import BaseModel


class ProductIn(BaseModel):
    name: str
    list_price: float
    discount_price: float


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    list_price: Optional[float] = None
    discount_price: Optional[float] = None


class ProductOut(BaseModel):
    id: int
    name: str
    list_price: float
    discount_price: float
