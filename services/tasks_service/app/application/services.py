from datetime import datetime
from uuid import UUID
import json
from .dto import (
    CreateTaskDTO, UpdateTaskDTO, ChangeStatusDTO, SetPriorityDTO,
    AssignTaskDTO, SetDueDateDTO, TaskDTO,
    CreateLabelDTO, LabelDTO,
)
from ..domain.entities import Task, Label, TaskStatus, TaskPriority
from ..domain.repositories import TaskRepository, LabelRepository
from ..infrastructure.cache import (
    get_cache, task_cache_key, project_tasks_cache_key, user_tasks_cache_key, label_cache_key,
)
from fastapi import HTTPException
import logging
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

class TaskService:
    def __init__(self, repo: TaskRepository):
        self._repo = repo
        self._cache = get_cache()

    def create_task(self, dto: CreateTaskDTO) -> TaskDTO:
        """Создать задачу с распределённой транзакцией (оркестрация)"""
        from ..infrastructure.external_client import get_notification_client

        # Сохранить задачу в БД
        task = Task(
            project_id=dto.project_id,
            title=dto.title,
            description=dto.description,
            priority=dto.priority,
            assignee_id=dto.assignee_id,
            creator_id=dto.creator_id,
            due_date=dto.due_date,
        )
        self._repo.save(task)

        # Попытаться создать уведомление
        notification_client = get_notification_client()
        notification_created = False

        if dto.assignee_id:
            # Уведомляем исполнителя о назначении задачи
            notification_result = notification_client.create_notification(
                user_id=dto.assignee_id,
                title="Новая задача",
                message=f"Вам назначена задача: {dto.title}",
                channel="in-app"
            )

            if notification_result:
                notification_created = True
            else:
                logger.warning("Не удалось создать уведомление, выполняем компенсацию")

        # Если уведомление не создалось — удаляем задачу (компенсация)
        if dto.assignee_id and not notification_created:
            logger.error(f"Компенсация: удаляем задачу {task.id} из-за ошибки уведомления")
            self._repo.delete(task.id)
            raise HTTPException(
                status_code=400,
                detail="Не удалось создать уведомление: notifications_service недоступен. Задача отменена."
            )

        # Инвалидация кеша
        self._cache.delete(project_tasks_cache_key(dto.project_id))
        if dto.assignee_id:
            self._cache.delete(user_tasks_cache_key(dto.assignee_id))

        return self._to_dto(task)

    def create_task_outbox(self, dto: CreateTaskDTO) -> TaskDTO:
        """Создать задачу с Transaction Outbox (асинхронно)"""
        from ..infrastructure.outbox_repository import OutboxRepository
        from ..infrastructure.database import SessionLocal

        logger.info(f"Создание задачи (outbox): {dto.title}")

        # Создаём сессию БД для атомарной записи
        db: Session = SessionLocal()
        try:
            # 1. Сохраняем задачу
            task = Task(
                project_id=dto.project_id,
                title=dto.title,
                description=dto.description,
                priority=dto.priority,
                assignee_id=dto.assignee_id,
                creator_id=dto.creator_id,
                due_date=dto.due_date,
            )
            self._repo.save(task)

            # 2. Если есть исполнитель — записываем событие в outbox
            if dto.assignee_id:
                outbox_repo = OutboxRepository(db)
                outbox_repo.save_event(
                    event_type="task.created",
                    payload={
                        "task_id": str(task.id),
                        "assignee_id": str(dto.assignee_id),
                        "title": dto.title,
                        "message": f"Вам назначена задача: {dto.title}",
                    }
                )

            # 3. Коммитим ВСЁ в одной транзакции
            db.commit()
            logger.info(f"Задача и событие сохранены атомарно: {task.id}")

        except Exception as e:
            db.rollback()
            logger.error(f"Ошибка при создании задачи: {e}")
            raise
        finally:
            db.close()

        # Инвалидация кеша
        self._cache.delete(project_tasks_cache_key(dto.project_id))
        if dto.assignee_id:
            self._cache.delete(user_tasks_cache_key(dto.assignee_id))

        logger.info(f"Задача создана (outbox): {task.id}")

        return self._to_dto(task)

    def get_task(self, task_id: UUID) -> TaskDTO:
        """Получить задачу с кешированием."""
        cache_key = task_cache_key(task_id)

        cached = self._cache.get(cache_key)
        if cached:
            task_dict = json.loads(cached)
            return TaskDTO(**task_dict)

        task = self._repo.find_by_id(task_id)
        if not task:
            raise LookupError("Task not found")

        task_dto = self._to_dto(task)
        self._cache.set(cache_key, json.dumps(task_dto.__dict__, default=str))

        return task_dto

    def get_project_tasks(self, project_id: UUID) -> list[TaskDTO]:
        """Получить задачи проекта с кешированием."""
        cache_key = project_tasks_cache_key(project_id)

        cached = self._cache.get(cache_key)
        if cached:
            tasks_list = json.loads(cached)
            return [TaskDTO(**t) for t in tasks_list]

        tasks = self._repo.find_by_project_id(project_id)
        tasks_dto = [self._to_dto(t) for t in tasks]

        self._cache.set(cache_key, json.dumps([t.__dict__ for t in tasks_dto], default=str))

        return tasks_dto

    def get_user_tasks(self, assignee_id: UUID) -> list[TaskDTO]:
        """Получить задачи пользователя с кешированием."""
        cache_key = user_tasks_cache_key(assignee_id)

        cached = self._cache.get(cache_key)
        if cached:
            tasks_list = json.loads(cached)
            return [TaskDTO(**t) for t in tasks_list]

        tasks = self._repo.find_by_assignee_id(assignee_id)
        tasks_dto = [self._to_dto(t) for t in tasks]

        self._cache.set(cache_key, json.dumps([t.__dict__ for t in tasks_dto], default=str))

        return tasks_dto

    def get_tasks_by_status(self, status: TaskStatus) -> list[TaskDTO]:
        return [self._to_dto(t) for t in self._repo.find_by_status(status)]

    def get_tasks_by_priority(self, priority: TaskPriority) -> list[TaskDTO]:
        return [self._to_dto(t) for t in self._repo.find_by_priority(priority)]

    def update_task(self, task_id: UUID, dto: UpdateTaskDTO) -> TaskDTO:
        task = self._repo.find_by_id(task_id)
        if not task:
            raise LookupError("Task not found")
        task.title = dto.title
        task.description = dto.description
        task.updated_at = datetime.utcnow()
        self._repo.save(task)

        # Инвалидация кеша
        self._cache.delete(task_cache_key(task_id))
        self._cache.delete(project_tasks_cache_key(task.project_id))

        return self._to_dto(task)

    def change_status(self, task_id: UUID, dto: ChangeStatusDTO) -> TaskDTO:
        task = self._repo.find_by_id(task_id)
        if not task:
            raise LookupError("Task not found")
        task.change_status(dto.status)
        self._repo.save(task)

        # Инвалидация кеша
        self._cache.delete(task_cache_key(task_id))
        self._cache.delete(project_tasks_cache_key(task.project_id))

        return self._to_dto(task)

    def set_priority(self, task_id: UUID, dto: SetPriorityDTO) -> TaskDTO:
        task = self._repo.find_by_id(task_id)
        if not task:
            raise LookupError("Task not found")
        task.set_priority(dto.priority)
        self._repo.save(task)

        # Инвалидация кеша
        self._cache.delete(task_cache_key(task_id))

        return self._to_dto(task)

    def assign_task(self, task_id: UUID, dto: AssignTaskDTO) -> TaskDTO:
        task = self._repo.find_by_id(task_id)
        if not task:
            raise LookupError("Task not found")
        task.assign_to(dto.assignee_id)
        self._repo.save(task)

        # Инвалидация кеша
        self._cache.delete(task_cache_key(task_id))

        return self._to_dto(task)

    def unassign_task(self, task_id: UUID) -> TaskDTO:
        task = self._repo.find_by_id(task_id)
        if not task:
            raise LookupError("Task not found")
        task.unassign()
        self._repo.save(task)

        # Инвалидация кеша
        self._cache.delete(task_cache_key(task_id))

        return self._to_dto(task)

    def set_due_date(self, task_id: UUID, dto: SetDueDateDTO) -> TaskDTO:
        task = self._repo.find_by_id(task_id)
        if not task:
            raise LookupError("Task not found")
        task.set_due_date(dto.due_date)
        self._repo.save(task)

        # Инвалидация кеша
        self._cache.delete(task_cache_key(task_id))

        return self._to_dto(task)

    def delete_task(self, task_id: UUID) -> None:
        task = self._repo.find_by_id(task_id)
        if task:
            self._cache.delete(task_cache_key(task_id))
            self._cache.delete(project_tasks_cache_key(task.project_id))
        self._repo.delete(task_id)

    def list_all(self) -> list[TaskDTO]:
        return [self._to_dto(t) for t in self._repo.list_all()]

    @staticmethod
    def _to_dto(task: Task) -> TaskDTO:
        return TaskDTO(
            id=task.id,
            project_id=task.project_id,
            title=task.title,
            description=task.description,
            status=task.status.value,
            priority=task.priority.value,
            assignee_id=str(task.assignee_id) if task.assignee_id else None,
            creator_id=str(task.creator_id),
            due_date=task.due_date.isoformat() if task.due_date else None,
            created_at=task.created_at.isoformat(),
            updated_at=task.updated_at.isoformat(),
        )


class LabelService:
    def __init__(self, repo: LabelRepository):
        self._repo = repo
        self._cache = get_cache()

    def create_label(self, dto: CreateLabelDTO) -> LabelDTO:
        if self._repo.find_by_name(dto.name):
            raise ValueError("Label with this name already exists")
        label = Label(name=dto.name, color=dto.color)
        self._repo.save(label)
        return self._to_dto(label)

    def get_label(self, label_id: UUID) -> LabelDTO:
        """Получить метку с кешированием."""
        cache_key = label_cache_key(label_id)

        cached = self._cache.get(cache_key)
        if cached:
            label_dict = json.loads(cached)
            return LabelDTO(**label_dict)

        label = self._repo.find_by_id(label_id)
        if not label:
            raise LookupError("Label not found")

        label_dto = self._to_dto(label)
        self._cache.set(cache_key, json.dumps(label_dto.__dict__, default=str))

        return label_dto

    def update_label(self, label_id: UUID, dto: CreateLabelDTO) -> LabelDTO:
        label = self._repo.find_by_id(label_id)
        if not label:
            raise LookupError("Label not found")
        label.rename(dto.name)
        label.set_color(dto.color)
        self._repo.save(label)

        # Инвалидация кеша
        self._cache.delete(label_cache_key(label_id))

        return self._to_dto(label)

    def delete_label(self, label_id: UUID) -> None:
        self._cache.delete(label_cache_key(label_id))
        self._repo.delete(label_id)

    def list_all(self) -> list[LabelDTO]:
        return [self._to_dto(l) for l in self._repo.list_all()]

    @staticmethod
    def _to_dto(label: Label) -> LabelDTO:
        return LabelDTO(
            id=label.id,
            name=label.name,
            color=label.color,
            created_at=label.created_at.isoformat(),
        )