from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionLocal
from app.services.fx_rate_service import FxRateService
import logging

logger = logging.getLogger(__name__)


async def fetch_daily_rates():
    """Задача для ежедневного получения валютных курсов"""
    async with AsyncSessionLocal() as session:
        try:
            fx_rate_service = FxRateService(session)
            count = await fx_rate_service.fetch_and_save_rates()
            logger.info(f"Получено и сохранено {count} валютных курсов")
        except Exception as e:
            logger.error(f"Ошибка при получении валютных курсов: {e}")


def start_fx_rate_scheduler():
    """Запускает планировщик для ежедневного получения курсов в 05:00"""
    scheduler = AsyncIOScheduler()
    
    # Задача выполняется каждый день в 05:00
    scheduler.add_job(
        fetch_daily_rates,
        trigger=CronTrigger(hour=5, minute=0),
        id="daily_fx_rates",
        name="Ежедневное получение валютных курсов",
        replace_existing=True,
    )
    
    scheduler.start()
    logger.info("Планировщик валютных курсов запущен (ежедневно в 05:00)")
    
    return scheduler
