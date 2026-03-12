from decimal import Decimal
from typing import Any, Dict

from pydantic import BaseModel, HttpUrl


class InvoiceRequest(BaseModel):
    request_id: str
    user_id: int
    amount: Decimal
    currency: str
    callback_url: HttpUrl
    payload: Dict[str, Any] | None = None


class InvoiceResponse(BaseModel):
    ok: bool
    request_id: str
    invoice_id: int
    original: Dict[str, Any]
    converted: Dict[str, Any]
