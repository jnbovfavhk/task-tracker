from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field


# Task Schemas

class CreateTaskRequest(BaseModel):
    project_id: UUID
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    priority: str = "medium"  # low, medium, high, critical
    assignee_id: UUID | None = None
    creator_id: UUID
    due_date: datetime | None = None


class UpdateTaskRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""


class ChangeStatusRequest(BaseModel):
    status: str  # todo, in_progress, in_review, done, closed


class SetPriorityRequest(BaseModel):
    priority: str  # low, medium, high, critical


class AssignTaskRequest(BaseModel):
    assignee_id: UUID


class SetDueDateRequest(BaseModel):
    due_date: datetime


class TaskResponse(BaseModel):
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


# Label Schemas

class CreateLabelRequest(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    color: str = "#000000"


class LabelResponse(BaseModel):
    id: UUID
    name: str
    color: str
    created_at: str