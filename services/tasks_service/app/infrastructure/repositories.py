from uuid import UUID
from sqlalchemy.orm import Session
from ..domain.entities import Task, Label, TaskStatus, TaskPriority
from ..domain.repositories import TaskRepository, LabelRepository
from .models import TaskORM, LabelORM


class PostgresTaskRepository(TaskRepository):
    """PostgreSQL реализация репозитория задач."""

    def __init__(self, db: Session):
        self._db = db

    def save(self, task: Task) -> None:
        existing = self._db.query(TaskORM).filter(TaskORM.id == task.id).first()

        if existing:
            existing.title = task.title
            existing.description = task.description
            existing.status = task.status
            existing.priority = task.priority
            existing.assignee_id = task.assignee_id
            existing.due_date = task.due_date
            existing.updated_at = task.updated_at
        else:
            task_orm = TaskORM(
                id=task.id,
                project_id=task.project_id,
                title=task.title,
                description=task.description,
                status=task.status,
                priority=task.priority,
                assignee_id=task.assignee_id,
                creator_id=task.creator_id,
                due_date=task.due_date,
                created_at=task.created_at,
                updated_at=task.updated_at,
            )
            self._db.add(task_orm)

        self._db.commit()

    def find_by_id(self, task_id: UUID) -> Task | None:
        task_orm = self._db.query(TaskORM).filter(TaskORM.id == task_id).first()

        if not task_orm:
            return None

        return Task(
            id=task_orm.id,
            project_id=task_orm.project_id,
            title=task_orm.title,
            description=task_orm.description,
            status=task_orm.status,
            priority=task_orm.priority,
            assignee_id=task_orm.assignee_id,
            creator_id=task_orm.creator_id,
            due_date=task_orm.due_date,
            created_at=task_orm.created_at,
            updated_at=task_orm.updated_at,
        )

    def find_by_project_id(self, project_id: UUID) -> list[Task]:
        tasks_orm = self._db.query(TaskORM).filter(TaskORM.project_id == project_id).all()

        return [
            Task(
                id=t.id,
                project_id=t.project_id,
                title=t.title,
                description=t.description,
                status=t.status,
                priority=t.priority,
                assignee_id=t.assignee_id,
                creator_id=t.creator_id,
                due_date=t.due_date,
                created_at=t.created_at,
                updated_at=t.updated_at,
            )
            for t in tasks_orm
        ]

    def find_by_assignee_id(self, assignee_id: UUID) -> list[Task]:
        tasks_orm = self._db.query(TaskORM).filter(TaskORM.assignee_id == assignee_id).all()

        return [
            Task(
                id=t.id,
                project_id=t.project_id,
                title=t.title,
                description=t.description,
                status=t.status,
                priority=t.priority,
                assignee_id=t.assignee_id,
                creator_id=t.creator_id,
                due_date=t.due_date,
                created_at=t.created_at,
                updated_at=t.updated_at,
            )
            for t in tasks_orm
        ]

    def find_by_status(self, status: TaskStatus) -> list[Task]:
        tasks_orm = self._db.query(TaskORM).filter(TaskORM.status == status).all()

        return [
            Task(
                id=t.id,
                project_id=t.project_id,
                title=t.title,
                description=t.description,
                status=t.status,
                priority=t.priority,
                assignee_id=t.assignee_id,
                creator_id=t.creator_id,
                due_date=t.due_date,
                created_at=t.created_at,
                updated_at=t.updated_at,
            )
            for t in tasks_orm
        ]

    def find_by_priority(self, priority: TaskPriority) -> list[Task]:
        tasks_orm = self._db.query(TaskORM).filter(TaskORM.priority == priority).all()

        return [
            Task(
                id=t.id,
                project_id=t.project_id,
                title=t.title,
                description=t.description,
                status=t.status,
                priority=t.priority,
                assignee_id=t.assignee_id,
                creator_id=t.creator_id,
                due_date=t.due_date,
                created_at=t.created_at,
                updated_at=t.updated_at,
            )
            for t in tasks_orm
        ]

    def delete(self, task_id: UUID) -> None:
        self._db.query(TaskORM).filter(TaskORM.id == task_id).delete()
        self._db.commit()

    def list_all(self) -> list[Task]:
        tasks_orm = self._db.query(TaskORM).all()

        return [
            Task(
                id=t.id,
                project_id=t.project_id,
                title=t.title,
                description=t.description,
                status=t.status,
                priority=t.priority,
                assignee_id=t.assignee_id,
                creator_id=t.creator_id,
                due_date=t.due_date,
                created_at=t.created_at,
                updated_at=t.updated_at,
            )
            for t in tasks_orm
        ]


class PostgresLabelRepository(LabelRepository):
    """PostgreSQL реализация репозитория меток."""

    def __init__(self, db: Session):
        self._db = db

    def save(self, label: Label) -> None:
        existing = self._db.query(LabelORM).filter(LabelORM.id == label.id).first()

        if existing:
            existing.name = label.name
            existing.color = label.color
        else:
            label_orm = LabelORM(
                id=label.id,
                name=label.name,
                color=label.color,
                created_at=label.created_at,
            )
            self._db.add(label_orm)

        self._db.commit()

    def find_by_id(self, label_id: UUID) -> Label | None:
        label_orm = self._db.query(LabelORM).filter(LabelORM.id == label_id).first()

        if not label_orm:
            return None

        return Label(
            id=label_orm.id,
            name=label_orm.name,
            color=label_orm.color,
            created_at=label_orm.created_at,
        )

    def find_by_name(self, name: str) -> Label | None:
        label_orm = self._db.query(LabelORM).filter(LabelORM.name == name).first()

        if not label_orm:
            return None

        return Label(
            id=label_orm.id,
            name=label_orm.name,
            color=label_orm.color,
            created_at=label_orm.created_at,
        )

    def delete(self, label_id: UUID) -> None:
        self._db.query(LabelORM).filter(LabelORM.id == label_id).delete()
        self._db.commit()

    def list_all(self) -> list[Label]:
        labels_orm = self._db.query(LabelORM).all()

        return [
            Label(
                id=l.id,
                name=l.name,
                color=l.color,
                created_at=l.created_at,
            )
            for l in labels_orm
        ]