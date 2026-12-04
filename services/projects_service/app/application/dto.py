from dataclasses import dataclass
from uuid import UUID


# Project DTOs

@dataclass
class CreateProjectDTO:
    name: str
    description: str
    owner_id: UUID


@dataclass
class UpdateProjectDTO:
    name: str
    description: str


@dataclass
class ProjectDTO:
    id: UUID
    name: str
    description: str
    owner_id: UUID
    created_at: str
    updated_at: str


# Board DTOs

@dataclass
class CreateBoardDTO:
    project_id: UUID
    name: str


@dataclass
class BoardDTO:
    id: UUID
    project_id: UUID
    name: str
    created_at: str


# Column DTOs

@dataclass
class CreateColumnDTO:
    board_id: UUID
    name: str
    order: int = 0


@dataclass
class MoveColumnDTO:
    new_order: int


@dataclass
class ColumnDTO:
    id: UUID
    board_id: UUID
    name: str
    order: int
    created_at: str