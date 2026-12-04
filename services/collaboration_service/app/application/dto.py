from dataclasses import dataclass
from uuid import UUID



@dataclass
class CreateCommentDTO:
    task_id: UUID
    author_id: UUID
    text: str


@dataclass
class UpdateCommentDTO:
    text: str


@dataclass
class CommentDTO:
    id: UUID
    task_id: UUID
    author_id: UUID
    text: str
    created_at: str
    updated_at: str


# --- Attachment DTOs ---

@dataclass
class CreateAttachmentDTO:
    task_id: UUID
    filename: str
    file_url: str
    file_size: int = 0
    mime_type: str = "application/octet-stream"


@dataclass
class AttachmentDTO:
    id: UUID
    task_id: UUID
    filename: str
    file_url: str
    file_size: int
    mime_type: str
    uploaded_at: str