from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from uuid import UUID
from .schemas import (
    CreateTaskRequest, UpdateTaskRequest, ChangeStatusRequest,
    SetPriorityRequest, AssignTaskRequest, SetDueDateRequest, TaskResponse,
    CreateLabelRequest, LabelResponse,
)
from ..application.services import TaskService, LabelService
from ..application.dto import (
    CreateTaskDTO, UpdateTaskDTO, ChangeStatusDTO, SetPriorityDTO,
    AssignTaskDTO, SetDueDateDTO,
    CreateLabelDTO,
)
from ..domain.entities import TaskStatus, TaskPriority
from ..infrastructure.repositories import PostgresTaskRepository, PostgresLabelRepository
from ..infrastructure.database import get_db
from ..infrastructure.auth import get_current_user


# --- Tasks Router ---

tasks_router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_task_service(db: Session = Depends(get_db)) -> TaskService:
    repo = PostgresTaskRepository(db)
    return TaskService(repo)


@tasks_router.post("", response_model=TaskResponse, status_code=201)
def create_task(req: CreateTaskRequest, service: TaskService = Depends(get_task_service), current_user: dict = Depends(get_current_user)):
    try:
        dto = CreateTaskDTO(
            project_id=req.project_id,
            title=req.title,
            description=req.description,
            priority=TaskPriority(req.priority),
            assignee_id=req.assignee_id,
            creator_id=current_user["user_id"],
            due_date=req.due_date,
        )
        return service.create_task(dto)
    except RuntimeError as e:
        # Ошибка компенсации
        raise HTTPException(status_code=500, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@tasks_router.post("/async", response_model=TaskResponse, status_code=201)
def create_task_async(
    req: CreateTaskRequest,
    service: TaskService = Depends(get_task_service),
    current_user: dict = Depends(get_current_user)
):
    """Создать задачу с Transaction Outbox (асинхронно)"""
    dto = CreateTaskDTO(
        project_id=req.project_id,
        title=req.title,
        description=req.description,
        priority=TaskPriority(req.priority),
        assignee_id=req.assignee_id,
        creator_id=current_user["user_id"],
        due_date=req.due_date,
    )
    return service.create_task_outbox(dto)

@tasks_router.get("", response_model=list[TaskResponse])
def list_tasks(
    project_id: UUID | None = Query(None),
    assignee_id: UUID | None = Query(None),
    status: str | None = Query(None),
    priority: str | None = Query(None),
    service: TaskService = Depends(get_task_service),
):
    if project_id:
        return service.get_project_tasks(project_id)
    if assignee_id:
        return service.get_user_tasks(assignee_id)
    if status:
        return service.get_tasks_by_status(TaskStatus(status))
    if priority:
        return service.get_tasks_by_priority(TaskPriority(priority))
    return service.list_all()


@tasks_router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
    current_user: dict = Depends(get_current_user)
):
    try:
        return service.get_task(task_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Task not found")


@tasks_router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: UUID,
    req: UpdateTaskRequest,
    service: TaskService = Depends(get_task_service),
):
    try:
        dto = UpdateTaskDTO(title=req.title, description=req.description)
        return service.update_task(task_id, dto)
    except LookupError:
        raise HTTPException(status_code=404, detail="Task not found")


@tasks_router.patch("/{task_id}/status", response_model=TaskResponse)
def change_status(
    task_id: UUID,
    req: ChangeStatusRequest,
    service: TaskService = Depends(get_task_service),
):
    try:
        dto = ChangeStatusDTO(status=TaskStatus(req.status))
        return service.change_status(task_id, dto)
    except LookupError:
        raise HTTPException(status_code=404, detail="Task not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@tasks_router.patch("/{task_id}/priority", response_model=TaskResponse)
def set_priority(
    task_id: UUID,
    req: SetPriorityRequest,
    service: TaskService = Depends(get_task_service),
):
    try:
        dto = SetPriorityDTO(priority=TaskPriority(req.priority))
        return service.set_priority(task_id, dto)
    except LookupError:
        raise HTTPException(status_code=404, detail="Task not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@tasks_router.patch("/{task_id}/assign", response_model=TaskResponse)
def assign_task(
    task_id: UUID,
    req: AssignTaskRequest,
    service: TaskService = Depends(get_task_service),
):
    try:
        dto = AssignTaskDTO(assignee_id=req.assignee_id)
        return service.assign_task(task_id, dto)
    except LookupError:
        raise HTTPException(status_code=404, detail="Task not found")


@tasks_router.delete("/{task_id}/assign", response_model=TaskResponse)
def unassign_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
):
    try:
        return service.unassign_task(task_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Task not found")


@tasks_router.patch("/{task_id}/due-date", response_model=TaskResponse)
def set_due_date(
    task_id: UUID,
    req: SetDueDateRequest,
    service: TaskService = Depends(get_task_service),
):
    try:
        dto = SetDueDateDTO(due_date=req.due_date)
        return service.set_due_date(task_id, dto)
    except LookupError:
        raise HTTPException(status_code=404, detail="Task not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@tasks_router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
    current_user: dict = Depends(get_current_user)
):
    service.delete_task(task_id)


# --- Labels Router ---

labels_router = APIRouter(prefix="/labels", tags=["labels"])


def get_label_service(db: Session = Depends(get_db)) -> LabelService:
    repo = PostgresLabelRepository(db)
    return LabelService(repo)


@labels_router.post("", response_model=LabelResponse, status_code=201)
def create_label(
    req: CreateLabelRequest,
    service: LabelService = Depends(get_label_service),
):
    try:
        dto = CreateLabelDTO(name=req.name, color=req.color)
        return service.create_label(dto)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@labels_router.get("", response_model=list[LabelResponse])
def list_labels(
    service: LabelService = Depends(get_label_service),
):
    return service.list_all()


@labels_router.get("/{label_id}", response_model=LabelResponse)
def get_label(
    label_id: UUID,
    service: LabelService = Depends(get_label_service),
):
    try:
        return service.get_label(label_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Label not found")


@labels_router.patch("/{label_id}", response_model=LabelResponse)
def update_label(
    label_id: UUID,
    req: CreateLabelRequest,
    service: LabelService = Depends(get_label_service),
):
    try:
        dto = CreateLabelDTO(name=req.name, color=req.color)
        return service.update_label(label_id, dto)
    except LookupError:
        raise HTTPException(status_code=404, detail="Label not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@labels_router.delete("/{label_id}", status_code=204)
def delete_label(
    label_id: UUID,
    service: LabelService = Depends(get_label_service),
):
    service.delete_label(label_id)