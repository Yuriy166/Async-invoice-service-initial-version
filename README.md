# Async Invoice Service

Асинхронный сервис для создания инвойсов с автоматической конвертацией валют и ежедневным обновлением валютных курсов.

## Технологический стек

- Python 3.10+
- FastAPI
- SQLAlchemy (AsyncEngine + AsyncSession)
- PostgreSQL
- asyncio
- pytest

## Структура проекта

```
async_invoice/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Точка входа приложения
│   ├── config.py               # Конфигурация
│   ├── database.py             # Настройка БД
│   ├── models/                 # SQLAlchemy модели
│   ├── repositories/           # Репозитории (Repository pattern)
│   ├── services/               # Бизнес-логика
│   ├── api/                    # API endpoints
│   └── tasks/                  # Фоновые задачи
├── tests/                      # Тесты
├── alembic/                    # Миграции БД
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

## Установка и запуск

### Требования

- Python 3.10+
- Poetry
- PostgreSQL

### Установка зависимостей

```bash
poetry install
```

### Настройка окружения

Создайте файл `.env` в корне проекта:

```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/invoice_db
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

### Запуск с Docker Compose

```bash
docker-compose up -d
```

### Запуск миграций

```bash
poetry run alembic upgrade head
```

### Запуск приложения

```bash
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

Все API-эндпоинты под префиксом `/api`.

### POST /api/invoices

Создание инвойса с конвертацией валюты.

**Запрос:**
```json
{
  "request_id": "req-123",
  "user_id": 1,
  "amount": 100.50,
  "currency": "USD",
  "callback_url": "https://example.com/callback",
  "payload": {"order_id": "order-456"}
}
```

**Ответ:**
```json
{
  "ok": true,
  "request_id": "req-123",
  "invoice_id": 1,
  "original": {
    "amount": 100.50,
    "currency": "USD"
  },
  "converted": {
    "amount": 8500.00,
    "currency": "RUB"
  }
}
```

### GET /api/mock/rates

Mock endpoint для получения валютных курсов (для тестирования).

**Ответ:**
```json
{
  "rates": [
    {
      "base_currency": "USD",
      "quote_currency": "RUB",
      "rate": 85.0,
      "as_of_date": "2026-02-12"
    }
  ]
}
```

## Тесты

Запуск тестов:

```bash
poetry run pytest
```

С покрытием:

```bash
poetry run pytest --cov=app --cov-report=html
```

### Health и readiness

- `GET /health` — liveness (процесс жив).
- `GET /ready` — readiness (БД доступна, приложение готово к трафику).

## Примеры запросов

### Создание инвойса

```bash
curl -X POST http://localhost:8000/api/invoices \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": "req-123",
    "user_id": 1,
    "amount": 100.50,
    "currency": "USD",
    "callback_url": "https://example.com/callback",
    "payload": {"order_id": "order-456"}
  }'
```

### Получение mock курсов

```bash
curl http://localhost:8000/api/mock/rates
```

## Разработка

### Структура проекта

Проект использует паттерн Repository для работы с данными:

- `app/models/` - SQLAlchemy модели
- `app/repositories/` - Репозитории для работы с БД
- `app/services/` - Бизнес-логика
- `app/api/` - API endpoints
- `app/tasks/` - Фоновые задачи

### Создание миграций

```bash
poetry run alembic revision --autogenerate -m "description"
poetry run alembic upgrade head
```

## Фоновые задачи

Сервис автоматически получает валютные курсы каждый день в 05:00 (локальное время).
