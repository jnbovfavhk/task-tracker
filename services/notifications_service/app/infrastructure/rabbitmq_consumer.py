import json
import logging
import threading
from uuid import UUID

import pika

from ..application.dto import CreateNotificationDTO
from ..application.services import NotificationService
from ..infrastructure.database import SessionLocal
from ..infrastructure.repositories import PostgresNotificationRepository
from .config import settings
from .grpc_client import IdentityServiceClient

logger = logging.getLogger(__name__)


class NotificationConsumer:
    """Consumer для обработки событий из RabbitMQ"""

    def __init__(self):
        self._connection = None
        self._channel = None
        self._thread = None

    def start(self):
        """Запустить consumer в отдельном потоке"""
        self._thread = threading.Thread(target=self._consume, daemon=True)
        self._thread.start()
        logger.info("Consumer запущен, ожидание сообщений из очереди %s", settings.RABBITMQ_QUEUE)

    def stop(self):
        """Остановить consumer"""
        if self._connection and self._connection.is_open:
            self._connection.close()
        logger.info("Consumer остановлен")

    def _consume(self):
        """Основной цикл потребления сообщений"""
        try:
            self._connection = pika.BlockingConnection(pika.URLParameters(settings.RABBITMQ_URL))
            self._channel = self._connection.channel()
            self._channel.queue_declare(queue=settings.RABBITMQ_QUEUE, durable=True)
            self._channel.basic_consume(
                queue=settings.RABBITMQ_QUEUE,
                on_message_callback=self._on_message,
                auto_ack=False
            )

            self._channel.start_consuming()
        except Exception as e:
            logger.error("Критическая ошибка consumer: %s", e)

    def _on_message(self, ch, method, properties, body):
        """Обработчик одного сообщения"""
        db = None
        try:
            data = json.loads(body)
            logger.info("Получено событие: %s", data)

            db = SessionLocal()
            repo = PostgresNotificationRepository(db)
            service = NotificationService(repo)

            dto = CreateNotificationDTO(
                user_id=UUID(data["assignee_id"]),
                title=data.get("title", "Новая задача"),
                message=data.get("message", ""),
                channel=data.get("channel", "in-app")
            )

            # Получаем имя пользователя через gRPC
            identity_client = IdentityServiceClient()
            user_name = identity_client.get_user_name(dto.user_id)

            if user_name:
                # Персонализируем уведомление
                dto.title = f"{user_name}, {dto.title.lower()}"
                logger.info("Получено имя пользователя: %s", user_name)

            identity_client.close()

            service.create_notification(dto)
            logger.info("Уведомление создано для пользователя %s", dto.user_id)

            ch.basic_ack(delivery_tag=method.delivery_tag)

        except json.JSONDecodeError as e:
            logger.error("Ошибка парсинга JSON: %s", e)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        except Exception as e:
            logger.error("Ошибка обработки сообщения: %s", e)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
        finally:
            if db:
                db.close()