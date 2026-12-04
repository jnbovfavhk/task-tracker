from uuid import UUID
from pydantic import BaseModel, Field


# Project

class CreateProjectRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    owner_id: UUID


class UpdateProjectRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = ""


class ProjectResponse(BaseModel):
    id: UUID
    name: str
    description: str
    owner_id: UUID
    created_at: str
    updated_at: str


# Board

class CreateBoardRequest(BaseModel):
    project_id: UUID
    name: str = Field(min_length=1, max_length=100)


class BoardResponse(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    created_at: str


# Column

class CreateColumnRequest(BaseModel):
    board_id: UUID
    name: str = Field(min_length=1, max_length=100)
    order: int = 0


class MoveColumnRequest(BaseModel):
    new_order: int = Field(ge=0)


class ColumnResponse(BaseModel):
    id: UUID
    board_id: UUID
    name: str
    order: int
    created_at: str