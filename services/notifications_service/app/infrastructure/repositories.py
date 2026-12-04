from uuid import UUID
from sqlalchemy.orm import Session
from ..domain.entities import Notification
from ..domain.repositories import NotificationRepository
from .models import NotificationORM


class PostgresNotificationRepository(NotificationRepository):
    """PostgreSQL"""

    def __init__(self, db: Session):
        self._db = db

    def save(self, notification: Notification) -> None:
        existing = self._db.query(NotificationORM).filter(
            NotificationORM.id == notification.id
        ).first()

        if existing:
            existing.title = notification.title
            existing.message = notification.message
            existing.channel = notification.channel
            existing.is_read = notification.is_read
        else:
            notification_orm = NotificationORM(
                id=notification.id,
                user_id=notification.user_id,
                title=notification.title,
                message=notification.message,
                channel=notification.channel,
                is_read=notification.is_read,
                created_at=notification.created_at,
            )
            self._db.add(notification_orm)

        self._db.commit()

    def find_by_id(self, notification_id: UUID) -> Notification | None:
        notification_orm = self._db.query(NotificationORM).filter(
            NotificationORM.id == notification_id
        ).first()

        if not notification_orm:
            return None

        return Notification(
            id=notification_orm.id,
            user_id=notification_orm.user_id,
            title=notification_orm.title,
            message=notification_orm.message,
            channel=notification_orm.channel,
            is_read=notification_orm.is_read,
            created_at=notification_orm.created_at,
        )

    def find_by_user_id(self, user_id: UUID) -> list[Notification]:
        notifications_orm = self._db.query(NotificationORM).filter(
            NotificationORM.user_id == user_id
        ).all()

        return [
            Notification(
                id=n.id,
                user_id=n.user_id,
                title=n.title,
                message=n.message,
                channel=n.channel,
                is_read=n.is_read,
                created_at=n.created_at,
            )
            for n in notifications_orm
        ]

    def delete(self, notification_id: UUID) -> None:
        self._db.query(NotificationORM).filter(
            NotificationORM.id == notification_id
        ).delete()
        self._db.commit()

    def list_all(self) -> list[Notification]:
        notifications_orm = self._db.query(NotificationORM).all()

        return [
            Notification(
                id=n.id,
                user_id=n.user_id,
                title=n.title,
                message=n.message,
                channel=n.channel,
                is_read=n.is_read,
                created_at=n.created_at,
            )
            for n in notifications_orm
        ]