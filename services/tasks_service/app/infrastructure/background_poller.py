import time
import threading
import logging
import json
from sqlalchemy.orm import Session
from .database import SessionLocal
from .outbox_repository import OutboxRepository
from .external_client import get_notification_client
from uuid import UUID
from .rabbitmq_publisher import publish_to_rabbitmq

logger = logging.getLogger(__name__)


class OutboxPoller:
    """Фоновый poller для обработки событий из outbox"""

    def __init__(self, interval: int = 5):
        """
        interval: интервал опроса outbox в секундах
        """
        self._interval = interval
        self._running = False

    def start(self):
        """Запустить poller в отдельном потоке"""
        self._running = True
        thread = threading.Thread(target=self._run, daemon=True)
        thread.start()
        logger.info(f"Outbox poller запущен (интервал: {self._interval}с)")

    def stop(self):
        """Остановить poller"""
        self._running = False
        logger.info("Outbox poller остановлен")

    def _run(self):
        """Основной цикл poller."""
        while self._running:
            try:
                self._process_events()
            except Exception as e:
                logger.error(f"Ошибка в poller: {e}")

            time.sleep(self._interval)

    def _process_events(self):
        """Получить события из outbox и опубликовать их в RabbitMQ"""
        db: Session = SessionLocal()
        try:
            repo = OutboxRepository(db)
            events = repo.get_unprocessed(limit=10)

            if not events:
                return

            logger.info(f"Poller: найдено {len(events)} необработанных событий для отправки в RabbitMQ")

            for event in events:
                try:
                    publish_to_rabbitmq(
                        event.event_type,  # например, "task.created"
                        event.payload
                    )

                    repo.mark_processed(event.id)
                    logger.info(f"Событие {event.id} успешно опубликовано")

                except Exception as e:
                    # Если RabbitMQ недоступен, помечаем как ошибку для retry
                    error_msg = str(e)
                    repo.mark_failed(event.id, error_msg)
                    logger.error(f"Ошибка обработки события {event.id}: {error_msg}")

        except Exception as e:
            logger.error(f"Ошибка при работе с БД в poller: {e}")
        finally:
            db.close()