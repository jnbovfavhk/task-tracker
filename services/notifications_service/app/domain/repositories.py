from abc import ABC, abstractmethod
from uuid import UUID
from .entities import Notification


class NotificationRepository(ABC):
    """Интерфейс"""

    @abstractmethod
    def save(self, notification: Notification) -> None: ...

    @abstractmethod
    def find_by_id(self, notification_id: UUID) -> Notification | None: ...

    @abstractmethod
    def find_by_user_id(self, user_id: UUID) -> list[Notification]: ...

    @abstractmethod
    def delete(self, notification_id: UUID) -> None: ...

    @abstractmethod
    def list_all(self) -> list[Notification]: ...