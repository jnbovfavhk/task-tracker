from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4


@dataclass
class Project:
    """Проект."""
    id: UUID = field(default_factory=uuid4)
    name: str = ""
    description: str = ""
    owner_id: UUID = field(default_factory=uuid4)  # ссылка на User из identity_service
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def rename(self, new_name: str) -> None:
        """Переименовать проект."""
        if not new_name or not new_name.strip():
            raise ValueError("Project name cannot be empty")
        self.name = new_name
        self.updated_at = datetime.utcnow()


@dataclass
class Board:
    """доска внутри проекта (например, 'Sprint 1')"""
    id: UUID = field(default_factory=uuid4)
    project_id: UUID = field(default_factory=uuid4)
    name: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)

    def rename(self, new_name: str) -> None:
        if not new_name or not new_name.strip():
            raise ValueError("Board name cannot be empty")
        self.name = new_name


@dataclass
class Column:
    """колонка на доске"""
    id: UUID = field(default_factory=uuid4)
    board_id: UUID = field(default_factory=uuid4)
    name: str = ""
    order: int = 0  # позиция в канбане (0, 1, 2...)
    created_at: datetime = field(default_factory=datetime.utcnow)

    def rename(self, new_name: str) -> None:
        if not new_name or not new_name.strip():
            raise ValueError("Column name cannot be empty")
        self.name = new_name

    def move_to(self, new_order: int) -> None:
        """Переместить колонку на новую позицию."""
        if new_order < 0:
            raise ValueError("Order cannot be negative")
        self.order = new_order