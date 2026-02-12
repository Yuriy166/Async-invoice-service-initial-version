from datetime import date
from typing import List, Dict, Any
import httpx
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.fx_rate_repository import FxRateRepository
from app.config import settings


class FxRateService:
    def __init__(self, session: AsyncSession):
        self.fx_rate_repo = FxRateRepository(session)

    async def fetch_and_save_rates(self, api_url: str = None) -> int:
        """Получает курсы валют из API и сохраняет их в БД"""
        api_url = api_url or settings.fx_rates_api_url
        
        async with httpx.AsyncClient() as client:
            response = await client.get(api_url)
            response.raise_for_status()
            data = response.json()
        
        rates = data.get("rates", [])
        saved_count = 0
        
        for rate_data in rates:
            await self.fx_rate_repo.upsert_rate(
                base_currency=rate_data["base_currency"],
                quote_currency=rate_data["quote_currency"],
                rate=float(rate_data["rate"]),
                as_of_date=date.fromisoformat(rate_data["as_of_date"]),
                source=rate_data.get("source"),
            )
            saved_count += 1
        
        return saved_count

    async def get_rate(
        self, base_currency: str, quote_currency: str, as_of_date: date = None
    ) -> float:
        """Получает курс валюты. Если дата не указана, возвращает последний доступный курс"""
        if as_of_date is None:
            as_of_date = date.today()
        
        # Прямой курс
        rate = await self.fx_rate_repo.get_rate(base_currency, quote_currency, as_of_date)
        if rate:
            return float(rate.rate)
        
        # Попробуем найти последний доступный курс
        rate = await self.fx_rate_repo.get_latest_rate(base_currency, quote_currency)
        if rate:
            return float(rate.rate)
        
        # Обратный курс (если есть)
        reverse_rate = await self.fx_rate_repo.get_rate(
            quote_currency, base_currency, as_of_date
        )
        if reverse_rate:
            return 1.0 / float(reverse_rate.rate)
        
        # Последний обратный курс
        reverse_rate = await self.fx_rate_repo.get_latest_rate(
            quote_currency, base_currency
        )
        if reverse_rate:
            return 1.0 / float(reverse_rate.rate)
        
        raise ValueError(
            f"Курс валюты {base_currency}/{quote_currency} не найден"
        )
