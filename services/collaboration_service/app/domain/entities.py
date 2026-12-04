from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4


@dataclass
class Comment:
    """комментарий к задаче."""
    id: UUID = field(default_factory=uuid4)
    task_id: UUID = field(default_factory=uuid4)
    author_id: UUID = field(default_factory=uuid4)
    text: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def update_text(self, new_text: str) -> None:
        """Изменить текст комментария."""
        if not new_text or not new_text.strip():
            raise ValueError("Comment text cannot be empty")
        self.text = new_text
        self.updated_at = datetime.utcnow()


@dataclass
class Attachment:
    """файл, прикреплённый к задаче"""
    id: UUID = field(default_factory=uuid4)
    task_id: UUID = field(default_factory=uuid4)
    filename: str = ""
    file_url: str = ""
    file_size: int = 0  # в байтах
    mime_type: str = ""
    uploaded_at: datetime = field(default_factory=datetime.utcnow)

    # def delete(self) -> None:
    #     """Пометить как удалённый"""
    #     self.file_url = ""