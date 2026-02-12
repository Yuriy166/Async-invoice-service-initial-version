from typing import Optional
import httpx
from app.config import settings


class NotificationService:
    def __init__(self):
        self.telegram_token = settings.telegram_bot_token
        self.telegram_chat_id = settings.telegram_chat_id

    async def send_telegram_message(self, message: str) -> bool:
        """Отправляет сообщение в Telegram"""
        if not self.telegram_token or not self.telegram_chat_id:
            # Если токен не настроен, просто логируем
            print(f"[Telegram] {message}")
            return False
        
        url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
        payload = {
            "chat_id": self.telegram_chat_id,
            "text": message,
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, timeout=5.0)
                response.raise_for_status()
                return True
        except Exception as e:
            print(f"Ошибка отправки Telegram сообщения: {e}")
            return False

    async def send_http_callback(self, callback_url: str, data: dict) -> bool:
        """Отправляет HTTP callback на внешний сервис"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    callback_url, json=data, timeout=10.0
                )
                response.raise_for_status()
                return True
        except Exception as e:
            print(f"Ошибка отправки HTTP callback: {e}")
            return False
