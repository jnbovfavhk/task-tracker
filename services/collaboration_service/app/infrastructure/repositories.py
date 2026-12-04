from uuid import UUID
from sqlalchemy.orm import Session
from ..domain.entities import Comment, Attachment
from ..domain.repositories import CommentRepository, AttachmentRepository
from .models import CommentORM, AttachmentORM


class PostgresCommentRepository(CommentRepository):
    """PostgreSQL реализация репозитория комментариев."""

    def __init__(self, db: Session):
        self._db = db

    def save(self, comment: Comment) -> None:
        existing = self._db.query(CommentORM).filter(CommentORM.id == comment.id).first()

        if existing:
            existing.text = comment.text
            existing.updated_at = comment.updated_at
        else:
            comment_orm = CommentORM(
                id=comment.id,
                task_id=comment.task_id,
                author_id=comment.author_id,
                text=comment.text,
                created_at=comment.created_at,
                updated_at=comment.updated_at,
            )
            self._db.add(comment_orm)

        self._db.commit()

    def find_by_id(self, comment_id: UUID) -> Comment | None:
        comment_orm = self._db.query(CommentORM).filter(CommentORM.id == comment_id).first()

        if not comment_orm:
            return None

        return Comment(
            id=comment_orm.id,
            task_id=comment_orm.task_id,
            author_id=comment_orm.author_id,
            text=comment_orm.text,
            created_at=comment_orm.created_at,
            updated_at=comment_orm.updated_at,
        )

    def find_by_task_id(self, task_id: UUID) -> list[Comment]:
        comments_orm = self._db.query(CommentORM).filter(CommentORM.task_id == task_id).all()

        return [
            Comment(
                id=c.id,
                task_id=c.task_id,
                author_id=c.author_id,
                text=c.text,
                created_at=c.created_at,
                updated_at=c.updated_at,
            )
            for c in comments_orm
        ]

    def delete(self, comment_id: UUID) -> None:
        self._db.query(CommentORM).filter(CommentORM.id == comment_id).delete()
        self._db.commit()

    def list_all(self) -> list[Comment]:
        comments_orm = self._db.query(CommentORM).all()

        return [
            Comment(
                id=c.id,
                task_id=c.task_id,
                author_id=c.author_id,
                text=c.text,
                created_at=c.created_at,
                updated_at=c.updated_at,
            )
            for c in comments_orm
        ]


class PostgresAttachmentRepository(AttachmentRepository):
    """PostgreSQL реализация репозитория вложений."""

    def __init__(self, db: Session):
        self._db = db

    def save(self, attachment: Attachment) -> None:
        existing = self._db.query(AttachmentORM).filter(AttachmentORM.id == attachment.id).first()

        if existing:
            existing.filename = attachment.filename
            existing.file_url = attachment.file_url
            existing.file_size = attachment.file_size
            existing.mime_type = attachment.mime_type
        else:
            attachment_orm = AttachmentORM(
                id=attachment.id,
                task_id=attachment.task_id,
                filename=attachment.filename,
                file_url=attachment.file_url,
                file_size=attachment.file_size,
                mime_type=attachment.mime_type,
                uploaded_at=attachment.uploaded_at,
            )
            self._db.add(attachment_orm)

        self._db.commit()

    def find_by_id(self, attachment_id: UUID) -> Attachment | None:
        attachment_orm = self._db.query(AttachmentORM).filter(
            AttachmentORM.id == attachment_id
        ).first()

        if not attachment_orm:
            return None

        return Attachment(
            id=attachment_orm.id,
            task_id=attachment_orm.task_id,
            filename=attachment_orm.filename,
            file_url=attachment_orm.file_url,
            file_size=attachment_orm.file_size,
            mime_type=attachment_orm.mime_type,
            uploaded_at=attachment_orm.uploaded_at,
        )

    def find_by_task_id(self, task_id: UUID) -> list[Attachment]:
        attachments_orm = self._db.query(AttachmentORM).filter(
            AttachmentORM.task_id == task_id
        ).all()

        return [
            Attachment(
                id=a.id,
                task_id=a.task_id,
                filename=a.filename,
                file_url=a.file_url,
                file_size=a.file_size,
                mime_type=a.mime_type,
                uploaded_at=a.uploaded_at,
            )
            for a in attachments_orm
        ]

    def delete(self, attachment_id: UUID) -> None:
        self._db.query(AttachmentORM).filter(AttachmentORM.id == attachment_id).delete()
        self._db.commit()

    def list_all(self) -> list[Attachment]:
        attachments_orm = self._db.query(AttachmentORM).all()

        return [
            Attachment(
                id=a.id,
                task_id=a.task_id,
                filename=a.filename,
                file_url=a.file_url,
                file_size=a.file_size,
                mime_type=a.mime_type,
                uploaded_at=a.uploaded_at,
            )
            for a in attachments_orm
        ]