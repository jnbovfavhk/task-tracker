from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
from .schemas import (
    CreateCommentRequest, UpdateCommentRequest, CommentResponse,
    CreateAttachmentRequest, AttachmentResponse,
)
from ..application.services import CommentService, AttachmentService
from ..application.dto import CreateCommentDTO, UpdateCommentDTO, CreateAttachmentDTO
from ..infrastructure.repositories import (
    PostgresCommentRepository, PostgresAttachmentRepository,
)
from ..infrastructure.database import get_db


# --- Comments Router

comments_router = APIRouter(prefix="/comments", tags=["comments"])


def get_comment_service(db: Session = Depends(get_db)) -> CommentService:
    repo = PostgresCommentRepository(db)
    return CommentService(repo)


@comments_router.post("", response_model=CommentResponse, status_code=201)
def create_comment(
    req: CreateCommentRequest,
    service: CommentService = Depends(get_comment_service),
):
    dto = CreateCommentDTO(
        task_id=req.task_id,
        author_id=req.author_id,
        text=req.text,
    )
    return service.create_comment(dto)


@comments_router.get("", response_model=list[CommentResponse])
def list_comments(
    task_id: UUID | None = Query(None),
    service: CommentService = Depends(get_comment_service),
):
    if task_id:
        return service.get_task_comments(task_id)
    return []


@comments_router.get("/{comment_id}", response_model=CommentResponse)
def get_comment(
    comment_id: UUID,
    service: CommentService = Depends(get_comment_service),
):
    try:
        return service.get_comment(comment_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Comment not found")


@comments_router.patch("/{comment_id}", response_model=CommentResponse)
def update_comment(
    comment_id: UUID,
    req: UpdateCommentRequest,
    service: CommentService = Depends(get_comment_service),
):
    try:
        dto = UpdateCommentDTO(text=req.text)
        return service.update_comment(comment_id, dto)
    except LookupError:
        raise HTTPException(status_code=404, detail="Comment not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@comments_router.delete("/{comment_id}", status_code=204)
def delete_comment(
    comment_id: UUID,
    service: CommentService = Depends(get_comment_service),
):
    service.delete_comment(comment_id)


# --- Attachments Router

attachments_router = APIRouter(prefix="/attachments", tags=["attachments"])


def get_attachment_service(db: Session = Depends(get_db)) -> AttachmentService:
    repo = PostgresAttachmentRepository(db)
    return AttachmentService(repo)


@attachments_router.post("", response_model=AttachmentResponse, status_code=201)
def create_attachment(
    req: CreateAttachmentRequest,
    service: AttachmentService = Depends(get_attachment_service),
):
    dto = CreateAttachmentDTO(
        task_id=req.task_id,
        filename=req.filename,
        file_url=req.file_url,
        file_size=req.file_size,
        mime_type=req.mime_type,
    )
    return service.create_attachment(dto)


@attachments_router.get("", response_model=list[AttachmentResponse])
def list_attachments(
    task_id: UUID | None = Query(None),
    service: AttachmentService = Depends(get_attachment_service),
):
    if task_id:
        return service.get_task_attachments(task_id)
    return service.list_attachments()


@attachments_router.get("/{attachment_id}", response_model=AttachmentResponse)
def get_attachment(
    attachment_id: UUID,
    service: AttachmentService = Depends(get_attachment_service),
):
    try:
        return service.get_attachment(attachment_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Attachment not found")


@attachments_router.delete("/{attachment_id}", status_code=204)
def delete_attachment(
    attachment_id: UUID,
    service: AttachmentService = Depends(get_attachment_service),
):
    service.delete_attachment(attachment_id)