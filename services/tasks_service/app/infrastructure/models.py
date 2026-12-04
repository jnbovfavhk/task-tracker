from sqlalchemy import Column, String, DateTime, Enum as SAEnum, Boolean, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from .database import Base
import uuid
from ..domain.entities import TaskStatus, TaskPriority


class TaskORM(Base):
    """SQLAlchemy модель задачи."""

    __tablename__ = "tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(String(5000), nullable=False, default="")
    status = Column(SAEnum(TaskStatus), nullable=False, default=TaskStatus.TODO)
    priority = Column(SAEnum(TaskPriority), nullable=False, default=TaskPriority.MEDIUM)
    assignee_id = Column(UUID(as_uuid=True), nullable=True)
    creator_id = Column(UUID(as_uuid=True), nullable=False)
    due_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class LabelORM(Base):
    """SQLAlchemy модель метки."""

    __tablename__ = "labels"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), nullable=False, unique=True)
    color = Column(String(7), nullable=False, default="#000000")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class OutboxORM(Base):
    """Transaction Outbox — таблица для асинхронной отправки событий."""
    __tablename__ = "outbox"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_type = Column(String(50), nullable=False)  # например, "task.created"
    payload = Column(Text, nullable=False)  # JSON с данными события
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed = Column(Boolean, nullable=False, default=False)
    retry_count = Column(Integer, nullable=False, default=0)
    last_error = Column(String(500), nullable=True)