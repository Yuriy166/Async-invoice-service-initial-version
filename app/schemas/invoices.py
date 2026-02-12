from typing import Any, Dict, Optional

from pydantic import BaseModel, HttpUrl


class InvoiceRequest(BaseModel):
    request_id: str
    user_id: int
    amount: float
    currency: str
    callback_url: HttpUrl
    payload: Optional[Dict[str, Any]] = None


class InvoiceResponse(BaseModel):
    ok: bool
    request_id: str
    invoice_id: int
    original: Dict[str, Any]
    converted: Dict[str, Any]

