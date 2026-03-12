from decimal import Decimal
from typing import List

from pydantic import BaseModel


class RateItem(BaseModel):
    base_currency: str
    quote_currency: str
    rate: Decimal
    as_of_date: str
    source: str = "mock"


class MockRatesResponse(BaseModel):
    rates: List[RateItem]

