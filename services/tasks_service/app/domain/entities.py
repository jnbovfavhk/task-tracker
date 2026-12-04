from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4


class TaskStatus(str, Enum):
    """Статусы задачи (жизненный цикл)"""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    DONE = "done"
    CLOSED = "closed"


class TaskPriority(str, Enum):
    """Приоритеты задачи"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Task:
    """задача (ядро системы)"""
    id: UUID = field(default_factory=uuid4)
    project_id: UUID = field(default_factory=uuid4)
    title: str = ""
    description: str = ""
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee_id: UUID | None = None
    creator_id: UUID = field(default_factory=uuid4)
    due_date: datetime | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))  # <-- lambda
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))  # <-- lambda

    def change_status(self, new_status: TaskStatus) -> None:
        if self.status == TaskStatus.CLOSED and new_status != TaskStatus.CLOSED:
            raise ValueError("Cannot reopen closed task")
        self.status = new_status
        self.updated_at = datetime.now(timezone.utc)

    def set_priority(self, new_priority: TaskPriority) -> None:
        self.priority = new_priority
        self.updated_at = datetime.now(timezone.utc)

    def assign_to(self, user_id: UUID) -> None:
        self.assignee_id = user_id
        self.updated_at = datetime.now(timezone.utc)

    def unassign(self) -> None:
        self.assignee_id = None
        self.updated_at = datetime.now(timezone.utc)

    def set_due_date(self, due_date: datetime) -> None:
        if due_date < datetime.now(timezone.utc):
            raise ValueError("Due date cannot be in the past")
        self.due_date = due_date
        self.updated_at = datetime.now(timezone.utc)


@dataclass
class Label:
    """метка для классификации задач"""
    id: UUID = field(default_factory=uuid4)
    name: str = ""
    color: str = "#000000"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))  # <-- lambda

    def rename(self, new_name: str) -> None:
        if not new_name or not new_name.strip():
            raise ValueError("Label name cannot be empty")
        self.name = new_name

    def set_color(self, new_color: str) -> None:
        if not new_color.startswith("#") or len(new_color) != 7:
            raise ValueError("Invalid color format. Use #RRGGBB")
        self.color = new_color