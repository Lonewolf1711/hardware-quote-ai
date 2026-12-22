from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    name: str
    category: Optional[str] = None
    unit: str
    price: Decimal


class QuoteCreate(BaseModel):
    customer_name: Optional[str] = None
    raw_boq: str


class LineUpdate(BaseModel):
    product_id: Optional[int] = None
    quantity: Optional[Decimal] = Field(default=None, gt=0)
    unit: Optional[str] = None
    confirm: bool = False


class QuoteLineOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    original_text: str
    product_id: Optional[int] = None
    quantity: Decimal
    unit: str
    unit_price: Optional[Decimal] = None
    line_total: Optional[Decimal] = None
    match_status: str
    product: Optional[ProductOut] = None


class QuoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_name: Optional[str] = None
    status: str
    raw_boq: str
    created_at: Optional[datetime] = None
    lines: list[QuoteLineOut] = []
    total: Decimal = Decimal("0")