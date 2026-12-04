from uuid import UUID
from pydantic import BaseModel, Field


# Comment

class CreateCommentRequest(BaseModel):
    task_id: UUID
    author_id: UUID
    text: str = Field(min_length=1, max_length=2000)


class UpdateCommentRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


class CommentResponse(BaseModel):
    id: UUID
    task_id: UUID
    author_id: UUID
    text: str
    created_at: str
    updated_at: str


# Attachment

class CreateAttachmentRequest(BaseModel):
    task_id: UUID
    filename: str
    file_url: str
    file_size: int = 0
    mime_type: str = "application/octet-stream"


class AttachmentResponse(BaseModel):
    id: UUID
    task_id: UUID
    filename: str
    file_url: str
    file_size: int
    mime_type: str
    uploaded_at: str