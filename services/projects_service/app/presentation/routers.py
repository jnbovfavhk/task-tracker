from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from uuid import UUID
from .schemas import (
    CreateProjectRequest, UpdateProjectRequest, ProjectResponse,
    CreateBoardRequest, BoardResponse,
    CreateColumnRequest, MoveColumnRequest, ColumnResponse,
)
from ..application.services import ProjectService, BoardService, ColumnService
from ..application.dto import (
    CreateProjectDTO, UpdateProjectDTO,
    CreateBoardDTO,
    CreateColumnDTO, MoveColumnDTO,
)
from ..infrastructure.repositories import (
    PostgresProjectRepository, PostgresBoardRepository, PostgresColumnRepository,
)
from ..infrastructure.database import get_db


# --- Projects Router ---

projects_router = APIRouter(prefix="/projects", tags=["projects"])


def get_project_service(db: Session = Depends(get_db)) -> ProjectService:
    repo = PostgresProjectRepository(db)
    return ProjectService(repo)


@projects_router.post("", response_model=ProjectResponse, status_code=201)
def create_project(
    req: CreateProjectRequest,
    service: ProjectService = Depends(get_project_service),
):
    dto = CreateProjectDTO(
        name=req.name,
        description=req.description,
        owner_id=req.owner_id,
    )
    return service.create_project(dto)


@projects_router.get("", response_model=list[ProjectResponse])
def list_projects(
    owner_id: UUID | None = Query(None),
    service: ProjectService = Depends(get_project_service),
):
    if owner_id:
        return service.get_user_projects(owner_id)
    return service.list_all()


@projects_router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: UUID,
    service: ProjectService = Depends(get_project_service),
):
    try:
        return service.get_project(project_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Project not found")


@projects_router.patch("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: UUID,
    req: UpdateProjectRequest,
    service: ProjectService = Depends(get_project_service),
):
    try:
        dto = UpdateProjectDTO(name=req.name, description=req.description)
        return service.update_project(project_id, dto)
    except LookupError:
        raise HTTPException(status_code=404, detail="Project not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@projects_router.delete("/{project_id}", status_code=204)
def delete_project(
    project_id: UUID,
    service: ProjectService = Depends(get_project_service),
):
    service.delete_project(project_id)


# --- Boards Router ---

boards_router = APIRouter(prefix="/boards", tags=["boards"])


def get_board_service(db: Session = Depends(get_db)) -> BoardService:
    repo = PostgresBoardRepository(db)
    return BoardService(repo)


@boards_router.post("", response_model=BoardResponse, status_code=201)
def create_board(
    req: CreateBoardRequest,
    service: BoardService = Depends(get_board_service),
):
    dto = CreateBoardDTO(project_id=req.project_id, name=req.name)
    return service.create_board(dto)


@boards_router.get("", response_model=list[BoardResponse])
def list_boards(
    project_id: UUID | None = Query(None),
    service: BoardService = Depends(get_board_service),
):
    if project_id:
        return service.get_project_boards(project_id)
    return service.list_all()


@boards_router.get("/{board_id}", response_model=BoardResponse)
def get_board(
    board_id: UUID,
    service: BoardService = Depends(get_board_service),
):
    try:
        return service.get_board(board_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Board not found")


@boards_router.delete("/{board_id}", status_code=204)
def delete_board(
    board_id: UUID,
    service: BoardService = Depends(get_board_service),
):
    service.delete_board(board_id)


# --- Columns Router ---

columns_router = APIRouter(prefix="/columns", tags=["columns"])


def get_column_service(db: Session = Depends(get_db)) -> ColumnService:
    repo = PostgresColumnRepository(db)
    return ColumnService(repo)


@columns_router.post("", response_model=ColumnResponse, status_code=201)
def create_column(
    req: CreateColumnRequest,
    service: ColumnService = Depends(get_column_service),
):
    dto = CreateColumnDTO(
        board_id=req.board_id,
        name=req.name,
        order=req.order,
    )
    return service.create_column(dto)


@columns_router.get("", response_model=list[ColumnResponse])
def list_columns(
    board_id: UUID | None = Query(None),
    service: ColumnService = Depends(get_column_service),
):
    if board_id:
        return service.get_board_columns(board_id)
    return service.list_all()


@columns_router.get("/{column_id}", response_model=ColumnResponse)
def get_column(
    column_id: UUID,
    service: ColumnService = Depends(get_column_service),
):
    try:
        return service.get_column(column_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Column not found")


@columns_router.patch("/{column_id}/move", response_model=ColumnResponse)
def move_column(
    column_id: UUID,
    req: MoveColumnRequest,
    service: ColumnService = Depends(get_column_service),
):
    try:
        dto = MoveColumnDTO(new_order=req.new_order)
        return service.move_column(column_id, dto)
    except LookupError:
        raise HTTPException(status_code=404, detail="Column not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@columns_router.delete("/{column_id}", status_code=204)
def delete_column(
    column_id: UUID,
    service: ColumnService = Depends(get_column_service),
):
    service.delete_column(column_id)