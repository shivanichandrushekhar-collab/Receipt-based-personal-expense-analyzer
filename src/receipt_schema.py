
from pydantic import BaseModel, Field
from typing import Optional, List


class ReceiptItem(BaseModel):

    description: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    amount: Optional[float] = None


class ReceiptData(BaseModel):

    merchant_name: Optional[str] = None
    receipt_number: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None

    items: List[ReceiptItem] = Field(
        default_factory=list
    )

    subtotal: Optional[float] = None
    tax: Optional[float] = None

    # Main receipt amount
    total_amount: Optional[float] = None

    currency: Optional[str] = None
