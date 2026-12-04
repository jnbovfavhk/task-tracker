from abc import ABC, abstractmethod
from uuid import UUID
from .entities import Task, Label, TaskStatus, TaskPriority


class TaskRepository(ABC):
    @abstractmethod
    def save(self, task: Task) -> None: ...

    @abstractmethod
    def find_by_id(self, task_id: UUID) -> Task | None: ...

    @abstractmethod
    def find_by_project_id(self, project_id: UUID) -> list[Task]: ...

    @abstractmethod
    def find_by_assignee_id(self, assignee_id: UUID) -> list[Task]: ...

    @abstractmethod
    def find_by_status(self, status: TaskStatus) -> list[Task]: ...

    @abstractmethod
    def find_by_priority(self, priority: TaskPriority) -> list[Task]: ...

    @abstractmethod
    def delete(self, task_id: UUID) -> None: ...

    @abstractmethod
    def list_all(self) -> list[Task]: ...


class LabelRepository(ABC):
    @abstractmethod
    def save(self, label: Label) -> None: ...

    @abstractmethod
    def find_by_id(self, label_id: UUID) -> Label | None: ...

    @abstractmethod
    def find_by_name(self, name: str) -> Label | None: ...

    @abstractmethod
    def delete(self, label_id: UUID) -> None: ...

    @abstractmethod
    def list_all(self) -> list[Label]: ...