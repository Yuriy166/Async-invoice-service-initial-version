import pytest
from datetime import date
from app.services.invoice_service import InvoiceService
from app.repositories.user_repository import UserRepository
from app.repositories.fx_rate_repository import FxRateRepository


@pytest.mark.asyncio
async def test_idempotency(db_session, sample_user, sample_fx_rate):
    """Тест идемпотентности - повторный запрос с тем же request_id должен вернуть существующий инвойс"""
    invoice_service = InvoiceService(db_session)
    
    request_id = "test-request-123"
    
    # Первое создание инвойса
    invoice1 = await invoice_service.create_invoice(
        request_id=request_id,
        user_id=1,
        amount=100.0,
        currency="USD",
        callback_url="https://example.com/callback",
    )
    
    # Второе создание с тем же request_id
    invoice2 = await invoice_service.create_invoice(
        request_id=request_id,
        user_id=1,
        amount=100.0,
        currency="USD",
        callback_url="https://example.com/callback",
    )
    
    # Должен вернуться тот же инвойс
    assert invoice1.id == invoice2.id
    assert invoice1.request_id == invoice2.request_id


@pytest.mark.asyncio
async def test_missing_fx_rate_error(db_session, sample_user):
    """Тест ошибки при отсутствии валютного курса"""
    invoice_service = InvoiceService(db_session)
    
    # Пытаемся создать инвойс без существующего курса валюты
    with pytest.raises(ValueError, match="Курс валюты.*не найден"):
        await invoice_service.create_invoice(
            request_id="test-request-456",
            user_id=1,
            amount=100.0,
            currency="EUR",  # Курса EUR/RUB нет в БД
            callback_url="https://example.com/callback",
        )


@pytest.mark.asyncio
async def test_currency_conversion(db_session, sample_user, sample_fx_rate):
    """Тест корректности конвертации валюты"""
    invoice_service = InvoiceService(db_session)
    
    # Создаем инвойс в USD, пользователь предпочитает RUB
    invoice = await invoice_service.create_invoice(
        request_id="test-request-789",
        user_id=1,
        amount=100.0,
        currency="USD",
        callback_url="https://example.com/callback",
    )
    
    # Проверяем конвертацию: 100 USD * 85 = 8500 RUB
    assert invoice.currency == "USD"
    assert float(invoice.amount) == 100.0
    assert invoice.converted_currency == "RUB"
    assert float(invoice.converted_amount) == 8500.0


@pytest.mark.asyncio
async def test_same_currency_no_conversion(db_session, sample_user):
    """Тест что при той же валюте конвертация не происходит"""
    invoice_service = InvoiceService(db_session)
    
    # Создаем инвойс в RUB, пользователь предпочитает RUB
    invoice = await invoice_service.create_invoice(
        request_id="test-request-same-currency",
        user_id=1,
        amount=1000.0,
        currency="RUB",
        callback_url="https://example.com/callback",
    )
    
    # Конвертация не должна происходить
    assert invoice.currency == "RUB"
    assert invoice.converted_currency == "RUB"
    assert float(invoice.amount) == float(invoice.converted_amount) == 1000.0
