from uuid import UUID
from pydantic import BaseModel


class CreateNotificationRequest(BaseModel):
    user_id: UUID
    title: str
    message: str
    channel: str = "in-app"


class NotificationResponse(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    message: str
    channel: str
    is_read: bool
    created_at: str