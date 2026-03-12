from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.api import invoices_router, mock_router
from app.tasks import start_fx_rate_scheduler
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    scheduler = start_fx_rate_scheduler()
    logger.info("Приложение запущено")
    yield
    # Shutdown
    scheduler.shutdown()
    logger.info("Приложение остановлено")


app = FastAPI(
    title="Async Invoice Service",
    description="Сервис для создания инвойсов с конвертацией валют",
    version="0.1.0",
    lifespan=lifespan,
)

# Все публичные API под префиксом /api (удобно для версионирования: /api/v1)
app.include_router(invoices_router, prefix="/api", tags=["invoices"])
app.include_router(mock_router, prefix="/api", tags=["mock"])


@app.get("/")
async def root():
    return {"message": "Async Invoice Service", "version": "0.1.0"}


@app.get("/health")
async def health():
    return {"status": "ok"}
