import pytest


@pytest.mark.asyncio
async def test_create_invoice_api(client, db_session, sample_user, sample_fx_rate):
    """Тест API создания инвойса"""
    response = await client.post(
        "/api/invoices",
        json={
            "request_id": "api-test-123",
            "user_id": 1,
            "amount": 50.0,
            "currency": "USD",
            "callback_url": "https://example.com/callback",
            "payload": {"order_id": "order-123"},
        },
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["request_id"] == "api-test-123"
    assert "invoice_id" in data
    assert data["original"]["amount"] == 50.0
    assert data["original"]["currency"] == "USD"
    assert data["converted"]["currency"] == "RUB"
    assert data["converted"]["amount"] == 4250.0  # 50 * 85


@pytest.mark.asyncio
async def test_mock_rates_api(client):
    """Тест mock API для получения курсов"""
    response = await client.get("/api/mock/rates")
    
    assert response.status_code == 200
    data = response.json()
    assert "rates" in data
    assert len(data["rates"]) > 0
    assert "base_currency" in data["rates"][0]
    assert "quote_currency" in data["rates"][0]
    assert "rate" in data["rates"][0]
    assert "as_of_date" in data["rates"][0]
