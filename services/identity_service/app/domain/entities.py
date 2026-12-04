from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4


@dataclass
class User:
    """Aggregate Root контекста Identity."""
    id: UUID = field(default_factory=uuid4)
    email: str = ""
    name: str = ""
    password_hash: str = ""
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    # не используется
    def change_email(self, new_email: str) -> None:
        if not new_email or "@" not in new_email:
            raise ValueError("Invalid email")
        self.email = new_email
        self.updated_at = datetime.utcnow()

    # не используется
    def deactivate(self) -> None:
        self.is_active = False
        self.updated_at = datetime.utcnow()