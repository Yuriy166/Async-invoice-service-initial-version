from fastapi import APIRouter
from datetime import date

from app.schemas.rates import MockRatesResponse, RateItem

router = APIRouter()


@router.get("/mock/rates", response_model=MockRatesResponse)
async def get_mock_rates():
    """Mock endpoint для получения валютных курсов"""
    today = date.today().isoformat()
    
    # Примерные курсы для тестирования
    rates = [
        RateItem(
            base_currency="USD",
            quote_currency="RUB",
            rate=85.0,
            as_of_date=today,
            source="mock",
        ),
        RateItem(
            base_currency="EUR",
            quote_currency="RUB",
            rate=92.5,
            as_of_date=today,
            source="mock",
        ),
        RateItem(
            base_currency="GBP",
            quote_currency="RUB",
            rate=108.0,
            as_of_date=today,
            source="mock",
        ),
        RateItem(
            base_currency="USD",
            quote_currency="EUR",
            rate=0.92,
            as_of_date=today,
            source="mock",
        ),
    ]
    
    return MockRatesResponse(rates=rates)
