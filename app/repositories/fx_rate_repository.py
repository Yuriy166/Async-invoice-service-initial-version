from typing import Optional
from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.dialects.postgresql import insert
from app.models.fx_rate import FxRate
from app.repositories.base_repository import BaseRepository


class FxRateRepository(BaseRepository[FxRate]):
    def __init__(self, session: AsyncSession):
        super().__init__(FxRate, session)

    async def get_rate(
        self, base_currency: str, quote_currency: str, as_of_date: date
    ) -> Optional[FxRate]:
        result = await self.session.execute(
            select(FxRate).where(
                and_(
                    FxRate.base_currency == base_currency,
                    FxRate.quote_currency == quote_currency,
                    FxRate.as_of_date == as_of_date,
                )
            )
        )
        return result.scalar_one_or_none()

    async def get_latest_rate(
        self, base_currency: str, quote_currency: str
    ) -> Optional[FxRate]:
        result = await self.session.execute(
            select(FxRate)
            .where(
                and_(
                    FxRate.base_currency == base_currency,
                    FxRate.quote_currency == quote_currency,
                )
            )
            .order_by(FxRate.as_of_date.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def upsert_rate(
        self,
        base_currency: str,
        quote_currency: str,
        rate: float,
        as_of_date: date,
        source: Optional[str] = None,
    ) -> FxRate:
        stmt = (
            insert(FxRate)
            .values(
                base_currency=base_currency,
                quote_currency=quote_currency,
                rate=rate,
                as_of_date=as_of_date,
                source=source,
            )
            .on_conflict_do_update(
                index_elements=["as_of_date", "base_currency", "quote_currency"],
                set_=dict(rate=rate, source=source),
            )
            .returning(FxRate)
        )
        result = await self.session.execute(stmt)
        await self.session.commit()
        return result.scalar_one()
