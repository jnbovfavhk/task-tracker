from uuid import UUID
import json
from .dto import CreateNotificationDTO, NotificationDTO
from ..domain.entities import Notification
from ..domain.repositories import NotificationRepository
from ..infrastructure.cache import (
    get_cache, notification_cache_key, user_notifications_cache_key
)


class NotificationService:
    def __init__(self, repo: NotificationRepository):
        self._repo = repo
        self._cache = get_cache()

    def create_notification(self, dto: CreateNotificationDTO) -> NotificationDTO:
        notification = Notification(
            user_id=dto.user_id,
            title=dto.title,
            message=dto.message,
            channel=dto.channel,
        )
        self._repo.save(notification)

        # Инвалидация кеша списка уведомлений пользователя
        self._cache.delete(user_notifications_cache_key(dto.user_id))

        return self._to_dto(notification)

    def get_notification(self, notification_id: UUID) -> NotificationDTO:
        """Получить уведомление с кешированием."""
        cache_key = notification_cache_key(notification_id)

        # Проверяем кеш
        cached = self._cache.get(cache_key)
        if cached:
            notification_dict = json.loads(cached)
            return NotificationDTO(**notification_dict)

        # Если нет в кеше идём в репозиторий
        notification = self._repo.find_by_id(notification_id)
        if not notification:
            raise LookupError("Notification not found")

        # Сохраняем в кеш
        notification_dto = self._to_dto(notification)
        self._cache.set(cache_key, json.dumps(notification_dto.__dict__, default=str))

        return notification_dto

    def get_user_notifications(self, user_id: UUID) -> list[NotificationDTO]:
        """Получить уведомления пользователя с кешированием"""
        cache_key = user_notifications_cache_key(user_id)

        # Проверяем кеш
        cached = self._cache.get(cache_key)
        if cached:
            notifications_list = json.loads(cached)
            return [NotificationDTO(**n) for n in notifications_list]

        # Если нет в кеше — идём в репозиторий
        notifications = self._repo.find_by_user_id(user_id)
        notifications_dto = [self._to_dto(n) for n in notifications]

        # Сохраняем в кеш
        self._cache.set(
            cache_key,
            json.dumps([n.__dict__ for n in notifications_dto], default=str)
        )

        return notifications_dto

    def list_notifications(self) -> list[NotificationDTO]:
        return [self._to_dto(n) for n in self._repo.list_all()]

    def mark_as_read(self, notification_id: UUID) -> NotificationDTO:
        notification = self._repo.find_by_id(notification_id)
        if not notification:
            raise LookupError("Notification not found")
        notification.mark_as_read()
        self._repo.save(notification)

        # Инвалидация кеша
        self._cache.delete(notification_cache_key(notification_id))
        self._cache.delete(user_notifications_cache_key(notification.user_id))

        return self._to_dto(notification)

    def delete_notification(self, notification_id: UUID) -> None:
        notification = self._repo.find_by_id(notification_id)
        if notification:
            self._cache.delete(notification_cache_key(notification_id))
            self._cache.delete(user_notifications_cache_key(notification.user_id))
        self._repo.delete(notification_id)

    @staticmethod
    def _to_dto(notification: Notification) -> NotificationDTO:
        return NotificationDTO(
            id=notification.id,
            user_id=notification.user_id,
            title=notification.title,
            message=notification.message,
            channel=notification.channel,
            is_read=notification.is_read,
            created_at=notification.created_at.isoformat(),
        )