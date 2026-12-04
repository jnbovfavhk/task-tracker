from uuid import UUID
import json
from .dto import (
    CreateCommentDTO, UpdateCommentDTO, CommentDTO,
    CreateAttachmentDTO, AttachmentDTO,
)
from ..domain.entities import Comment, Attachment
from ..domain.repositories import CommentRepository, AttachmentRepository
from ..infrastructure.cache import (
    get_cache, comment_cache_key, task_comments_cache_key,
    attachment_cache_key, task_attachments_cache_key,
)


class CommentService:
    def __init__(self, repo: CommentRepository):
        self._repo = repo
        self._cache = get_cache()

    def create_comment(self, dto: CreateCommentDTO) -> CommentDTO:
        comment = Comment(
            task_id=dto.task_id,
            author_id=dto.author_id,
            text=dto.text,
        )
        self._repo.save(comment)

        # Инвалидация кеша списка комментариев задачи
        self._cache.delete(task_comments_cache_key(dto.task_id))

        return self._to_dto(comment)

    def get_comment(self, comment_id: UUID) -> CommentDTO:
        """Получить комментарий с кешированием."""
        cache_key = comment_cache_key(comment_id)

        cached = self._cache.get(cache_key)
        if cached:
            comment_dict = json.loads(cached)
            return CommentDTO(**comment_dict)

        comment = self._repo.find_by_id(comment_id)
        if not comment:
            raise LookupError("Comment not found")

        comment_dto = self._to_dto(comment)
        self._cache.set(cache_key, json.dumps(comment_dto.__dict__, default=str))

        return comment_dto

    def get_task_comments(self, task_id: UUID) -> list[CommentDTO]:
        """Получить комментарии задачи с кешированием."""
        cache_key = task_comments_cache_key(task_id)

        cached = self._cache.get(cache_key)
        if cached:
            comments_list = json.loads(cached)
            return [CommentDTO(**c) for c in comments_list]

        comments = self._repo.find_by_task_id(task_id)
        comments_dto = [self._to_dto(c) for c in comments]

        self._cache.set(cache_key, json.dumps([c.__dict__ for c in comments_dto], default=str))

        return comments_dto

    def update_comment(self, comment_id: UUID, dto: UpdateCommentDTO) -> CommentDTO:
        comment = self._repo.find_by_id(comment_id)
        if not comment:
            raise LookupError("Comment not found")
        comment.update_text(dto.text)
        self._repo.save(comment)

        # Инвалидация кеша
        self._cache.delete(comment_cache_key(comment_id))
        self._cache.delete(task_comments_cache_key(comment.task_id))

        return self._to_dto(comment)

    def delete_comment(self, comment_id: UUID) -> None:
        comment = self._repo.find_by_id(comment_id)
        if comment:
            self._cache.delete(comment_cache_key(comment_id))
            self._cache.delete(task_comments_cache_key(comment.task_id))
        self._repo.delete(comment_id)

    @staticmethod
    def _to_dto(comment: Comment) -> CommentDTO:
        return CommentDTO(
            id=comment.id,
            task_id=comment.task_id,
            author_id=comment.author_id,
            text=comment.text,
            created_at=comment.created_at.isoformat(),
            updated_at=comment.updated_at.isoformat(),
        )


class AttachmentService:
    def __init__(self, repo: AttachmentRepository):
        self._repo = repo
        self._cache = get_cache()

    def create_attachment(self, dto: CreateAttachmentDTO) -> AttachmentDTO:
        attachment = Attachment(
            task_id=dto.task_id,
            filename=dto.filename,
            file_url=dto.file_url,
            file_size=dto.file_size,
            mime_type=dto.mime_type,
        )
        self._repo.save(attachment)

        # Инвалидация кеша
        self._cache.delete(task_attachments_cache_key(dto.task_id))

        return self._to_dto(attachment)

    def get_attachment(self, attachment_id: UUID) -> AttachmentDTO:
        """Получить вложение с кешированием."""
        cache_key = attachment_cache_key(attachment_id)

        cached = self._cache.get(cache_key)
        if cached:
            attachment_dict = json.loads(cached)
            return AttachmentDTO(**attachment_dict)

        attachment = self._repo.find_by_id(attachment_id)
        if not attachment:
            raise LookupError("Attachment not found")

        attachment_dto = self._to_dto(attachment)
        self._cache.set(cache_key, json.dumps(attachment_dto.__dict__, default=str))

        return attachment_dto

    def get_task_attachments(self, task_id: UUID) -> list[AttachmentDTO]:
        """Получить вложения задачи с кешированием."""
        cache_key = task_attachments_cache_key(task_id)

        cached = self._cache.get(cache_key)
        if cached:
            attachments_list = json.loads(cached)
            return [AttachmentDTO(**a) for a in attachments_list]

        attachments = self._repo.find_by_task_id(task_id)
        attachments_dto = [self._to_dto(a) for a in attachments]

        self._cache.set(cache_key, json.dumps([a.__dict__ for a in attachments_dto], default=str))

        return attachments_dto

    def list_attachments(self) -> list[AttachmentDTO]:
        return [self._to_dto(a) for a in self._repo.list_all()]

    def delete_attachment(self, attachment_id: UUID) -> None:
        attachment = self._repo.find_by_id(attachment_id)
        if attachment:
            self._cache.delete(attachment_cache_key(attachment_id))
            self._cache.delete(task_attachments_cache_key(attachment.task_id))
        self._repo.delete(attachment_id)

    @staticmethod
    def _to_dto(attachment: Attachment) -> AttachmentDTO:
        return AttachmentDTO(
            id=attachment.id,
            task_id=attachment.task_id,
            filename=attachment.filename,
            file_url=attachment.file_url,
            file_size=attachment.file_size,
            mime_type=attachment.mime_type,
            uploaded_at=attachment.uploaded_at.isoformat(),
        )