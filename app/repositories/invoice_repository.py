from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.invoice import Invoice
from app.repositories.base_repository import BaseRepository


class InvoiceRepository(BaseRepository[Invoice]):
    def __init__(self, session: AsyncSession):
        super().__init__(Invoice, session)

    async def get_by_request_id(self, request_id: str) -> Invoice | None:
        result = await self.session.execute(
            select(Invoice).where(Invoice.request_id == request_id)
        )
        return result.scalar_one_or_none()

    async def create_invoice(
        self,
        request_id: str,
        user_id: int,
        amount: Decimal,
        currency: str,
        converted_amount: Decimal,
        converted_currency: str,
        payload: dict | None = None,
    ) -> Invoice:
        invoice = Invoice(
            request_id=request_id,
            user_id=user_id,
            amount=amount,
            currency=currency,
            converted_amount=converted_amount,
            converted_currency=converted_currency,
            payload=payload,
        )
        self.session.add(invoice)
        await self.session.commit()
        await self.session.refresh(invoice)
        return invoice
