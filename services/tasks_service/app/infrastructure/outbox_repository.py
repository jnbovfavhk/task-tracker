from uuid import UUID
from sqlalchemy.orm import Session
from .models import OutboxORM
import logging

logger = logging.getLogger(__name__)


class OutboxRepository:
    """Репозиторий для работы с таблицей outbox."""

    def __init__(self, db: Session):
        self._db = db

    def save_event(self, event_type: str, payload: dict) -> None:
        """Сохранить событие в outbox (в той же транзакции, что и бизнес-данные)."""
        import json
        outbox_entry = OutboxORM(
            event_type=event_type,
            payload=json.dumps(payload, default=str),
        )
        self._db.add(outbox_entry)
        logger.info(f"Событие {event_type} сохранено в outbox")

    def get_unprocessed(self, limit: int = 10) -> list[OutboxORM]:
        """Получить необработанные события."""
        return self._db.query(OutboxORM).filter(
            OutboxORM.processed == False
        ).order_by(OutboxORM.created_at).limit(limit).all()

    def mark_processed(self, event_id: UUID) -> None:
        """Пометить событие как обработанное."""
        event = self._db.query(OutboxORM).filter(OutboxORM.id == event_id).first()
        if event:
            event.processed = True
            self._db.commit()
            logger.info(f"Событие {event_id} помечено как обработанное")

    def mark_failed(self, event_id: UUID, error: str) -> None:
        """Пометить событие как ошибочное (для retry)."""
        event = self._db.query(OutboxORM).filter(OutboxORM.id == event_id).first()
        if event:
            event.retry_count += 1
            event.last_error = error[:500]
            self._db.commit()
            logger.warning(f"Событие {event_id} ошибка (попытка {event.retry_count}): {error}")