from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4


@dataclass
class Notification:
    """Aggregate Root контекста Notifications."""
    id: UUID = field(default_factory=uuid4)
    user_id: UUID = field(default_factory=uuid4)
    title: str = ""
    message: str = ""
    channel: str = "in-app"  # in-app, email, telegram
    is_read: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)

    def mark_as_read(self) -> None:
        """Отметить уведомление как прочитанное."""
        self.is_read = True

    # def mark_as_unread(self) -> None:
    #     """Отметить как непрочитанное"""
    #     self.is_read = False