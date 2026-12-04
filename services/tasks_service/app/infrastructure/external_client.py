import httpx
import logging
from typing import Optional
from uuid import UUID
import os

logger = logging.getLogger(__name__)


class ExternalServiceClient:
    """HTTP-клиент для вызова других микросервисов"""

    def __init__(self, base_url: str, timeout: float = 5.0):
        self._base_url = base_url
        self._timeout = timeout

    def create_notification(self, user_id: UUID, title: str, message: str, channel: str = "in-app") -> Optional[dict]:
        """Создать уведомление через notifications_service"""
        url = f"{self._base_url}/notifications"
        payload = {
            "user_id": str(user_id),
            "title": title,
            "message": message,
            "channel": channel
        }

        try:
            with httpx.Client(timeout=self._timeout) as client:
                response = client.post(url, json=payload)

                if response.status_code == 201:
                    logger.info(f"Уведомление создано: {response.json()}")
                    return response.json()
                else:
                    logger.error(f"Ошибка создания уведомления: {response.status_code}")
                    return None
        except httpx.RequestError as e:
            logger.error(f"Не удалось подключиться к notifications_service: {e}")
            return None


# Глобальный экземпляр
_notification_client: Optional[ExternalServiceClient] = None


def get_notification_client() -> ExternalServiceClient:
    """Получить клиент для notifications_service"""
    global _notification_client
    if _notification_client is None:
        # URL берётся из переменной окружения или дефолтный
        base_url = os.getenv("NOTIFICATIONS_SERVICE_URL", "http://notifications_service:8000")
        _notification_client = ExternalServiceClient(base_url)
    return _notification_client