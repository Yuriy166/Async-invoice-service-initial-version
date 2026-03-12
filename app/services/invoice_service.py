from datetime import date
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.invoice import Invoice
from app.repositories.invoice_repository import InvoiceRepository
from app.repositories.user_repository import UserRepository
from app.services.fx_rate_service import FxRateService
from app.services.notification_service import NotificationService


class InvoiceService:
    def __init__(self, session: AsyncSession):
        self.user_repo = UserRepository(session)
        self.invoice_repo = InvoiceRepository(session)
        self.fx_rate_service = FxRateService(session)
        self.notification_service = NotificationService()

    async def create_invoice(
        self,
        request_id: str,
        user_id: int,
        amount: Decimal,
        currency: str,
        callback_url: str,
        payload: dict | None = None,
    ) -> Invoice:
        # Приводим сумму к Decimal на случай, если пришёл float
        if not isinstance(amount, Decimal):
            amount = Decimal(str(amount))

        # Проверка идемпотентности
        existing_invoice = await self.invoice_repo.get_by_request_id(request_id)
        if existing_invoice:
            return existing_invoice

        # Получение пользователя и его предпочтительной валюты
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError(f"Пользователь с id={user_id} не найден")

        preferred_currency = user.preferred_currency

        # Если валюта уже в предпочтительной, конвертация не нужна
        if currency == preferred_currency:
            converted_amount = amount
            converted_currency = preferred_currency
        else:
            # Получение курса валюты
            rate = await self.fx_rate_service.get_rate(
                currency, preferred_currency, date.today()
            )
            converted_amount = (amount * rate).quantize(Decimal("0.01"))
            converted_currency = preferred_currency

        # Создание инвойса
        invoice = await self.invoice_repo.create_invoice(
            request_id=request_id,
            user_id=user_id,
            amount=amount.quantize(Decimal("0.01")),
            currency=currency,
            converted_amount=converted_amount,
            converted_currency=converted_currency,
            payload=payload,
        )

        # Отправка уведомлений
        telegram_message = (
            f"Создан инвойс #{invoice.id}\n"
            f"Сумма: {amount} {currency}\n"
            f"Конвертировано: {converted_amount:.2f} {converted_currency}"
        )
        await self.notification_service.send_telegram_message(telegram_message)

        callback_data = {
            "invoice_id": invoice.id,
            "request_id": request_id,
            "user_id": user_id,
            "original": {"amount": float(amount), "currency": currency},
            "converted": {
                "amount": float(converted_amount),
                "currency": converted_currency,
            },
        }
        await self.notification_service.send_http_callback(callback_url, callback_data)

        return invoice
