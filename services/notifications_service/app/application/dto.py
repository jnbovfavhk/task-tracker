from dataclasses import dataclass
from uuid import UUID


@dataclass
class CreateNotificationDTO:
    user_id: UUID
    title: str
    message: str
    channel: str = "in-app"


@dataclass
class NotificationDTO:
    id: UUID
    user_id: UUID
    title: str
    message: str
    channel: str
    is_read: bool
    created_at: str  # ISO-формат для JSON