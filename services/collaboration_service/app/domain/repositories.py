from abc import ABC, abstractmethod
from uuid import UUID
from .entities import Comment, Attachment


class CommentRepository(ABC):
    @abstractmethod
    def save(self, comment: Comment) -> None: ...

    @abstractmethod
    def find_by_id(self, comment_id: UUID) -> Comment | None: ...

    @abstractmethod
    def find_by_task_id(self, task_id: UUID) -> list[Comment]: ...

    @abstractmethod
    def delete(self, comment_id: UUID) -> None: ...

    @abstractmethod
    def list_all(self) -> list[Comment]: ...


class AttachmentRepository(ABC):
    @abstractmethod
    def save(self, attachment: Attachment) -> None: ...

    @abstractmethod
    def find_by_id(self, attachment_id: UUID) -> Attachment | None: ...

    @abstractmethod
    def find_by_task_id(self, task_id: UUID) -> list[Attachment]: ...

    @abstractmethod
    def delete(self, attachment_id: UUID) -> None: ...

    @abstractmethod
    def list_all(self) -> list[Attachment]: ...