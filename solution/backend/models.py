import math
from typing import Optional

from pydantic import BaseModel, field_validator, model_validator


class ProductIn(BaseModel):
    name: str
    list_price: float
    discount_price: float

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("name must not be empty")
        return value

    @field_validator("list_price", "discount_price")
    @classmethod
    def price_must_be_finite_and_not_negative(cls, value: float) -> float:
        if not math.isfinite(value):
            raise ValueError("price must be a finite number")
        if value < 0:
            raise ValueError("price must not be negative")
        return value

    @model_validator(mode="after")
    def discount_must_not_exceed_list(self):
        if self.discount_price > self.list_price:
            raise ValueError("discount_price must not exceed list_price")
        return self


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    list_price: Optional[float] = None
    discount_price: Optional[float] = None


class ProductOut(BaseModel):
    id: int
    name: str
    list_price: float
    discount_price: float
