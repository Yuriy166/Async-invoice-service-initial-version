from typing import Optional

from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Все чувствительные настройки читаются только из env / .env.
    Лишние переменные окружения (например POSTGRES_USER и т.п.) игнорируются.
    """

    # Всегда берём строку подключения только из переменной окружения DATABASE_URL (.env)
    database_url: str
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    fx_rates_api_url: str = "http://localhost:8000/mock/rates"

    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()
