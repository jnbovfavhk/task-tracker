from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from ..domain.entities import TaskStatus, TaskPriority


# Task DTOs

@dataclass
class CreateTaskDTO:
    project_id: UUID
    title: str
    description: str
    priority: TaskPriority
    assignee_id: UUID | None
    creator_id: UUID
    due_date: datetime | None


@dataclass
class UpdateTaskDTO:
    title: str
    description: str


@dataclass
class ChangeStatusDTO:
    status: TaskStatus


@dataclass
class SetPriorityDTO:
    priority: TaskPriority


@dataclass
class AssignTaskDTO:
    assignee_id: UUID


@dataclass
class SetDueDateDTO:
    due_date: datetime


@dataclass
class TaskDTO:
    id: UUID
    project_id: UUID
    title: str
    description: str
    status: str
    priority: str
    assignee_id: str | None
    creator_id: str
    due_date: str | None
    created_at: str
    updated_at: str


# Label DTOs

@dataclass
class CreateLabelDTO:
    name: str
    color: str


@dataclass
class LabelDTO:
    id: UUID
    name: str
    color: str
    created_at: str