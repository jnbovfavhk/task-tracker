from datetime import datetime
from uuid import UUID
import json
from .dto import (
    CreateProjectDTO, UpdateProjectDTO, ProjectDTO,
    CreateBoardDTO, BoardDTO,
    CreateColumnDTO, MoveColumnDTO, ColumnDTO,
)
from ..domain.entities import Project, Board, Column
from ..domain.repositories import ProjectRepository, BoardRepository, ColumnRepository
from ..infrastructure.cache import (
    get_cache, project_cache_key, user_projects_cache_key,
    board_cache_key, project_boards_cache_key,
    column_cache_key, board_columns_cache_key,
)


class ProjectService:
    def __init__(self, repo: ProjectRepository):
        self._repo = repo
        self._cache = get_cache()

    def create_project(self, dto: CreateProjectDTO) -> ProjectDTO:
        project = Project(
            name=dto.name,
            description=dto.description,
            owner_id=dto.owner_id,
        )
        self._repo.save(project)

        # Инвалидация кеша
        self._cache.delete(user_projects_cache_key(dto.owner_id))

        return self._to_dto(project)

    def get_project(self, project_id: UUID) -> ProjectDTO:
        """Получить проект с кешированием."""
        cache_key = project_cache_key(project_id)

        cached = self._cache.get(cache_key)
        if cached:
            project_dict = json.loads(cached)
            return ProjectDTO(**project_dict)

        project = self._repo.find_by_id(project_id)
        if not project:
            raise LookupError("Project not found")

        project_dto = self._to_dto(project)
        self._cache.set(cache_key, json.dumps(project_dto.__dict__, default=str))

        return project_dto

    def get_user_projects(self, owner_id: UUID) -> list[ProjectDTO]:
        """Получить проекты пользователя с кешированием."""
        cache_key = user_projects_cache_key(owner_id)

        cached = self._cache.get(cache_key)
        if cached:
            projects_list = json.loads(cached)
            return [ProjectDTO(**p) for p in projects_list]

        projects = self._repo.find_by_owner_id(owner_id)
        projects_dto = [self._to_dto(p) for p in projects]

        self._cache.set(cache_key, json.dumps([p.__dict__ for p in projects_dto], default=str))

        return projects_dto

    def update_project(self, project_id: UUID, dto: UpdateProjectDTO) -> ProjectDTO:
        project = self._repo.find_by_id(project_id)
        if not project:
            raise LookupError("Project not found")
        project.rename(dto.name)
        project.description = dto.description
        self._repo.save(project)

        # Инвалидация кеша
        self._cache.delete(project_cache_key(project_id))
        self._cache.delete(user_projects_cache_key(project.owner_id))

        return self._to_dto(project)

    def delete_project(self, project_id: UUID) -> None:
        project = self._repo.find_by_id(project_id)
        if project:
            self._cache.delete(project_cache_key(project_id))
            self._cache.delete(user_projects_cache_key(project.owner_id))
        self._repo.delete(project_id)

    def list_all(self) -> list[ProjectDTO]:
        return [self._to_dto(p) for p in self._repo.list_all()]

    @staticmethod
    def _to_dto(project: Project) -> ProjectDTO:
        return ProjectDTO(
            id=project.id,
            name=project.name,
            description=project.description,
            owner_id=project.owner_id,
            created_at=project.created_at.isoformat(),
            updated_at=project.updated_at.isoformat(),
        )


class BoardService:
    def __init__(self, repo: BoardRepository):
        self._repo = repo
        self._cache = get_cache()

    def create_board(self, dto: CreateBoardDTO) -> BoardDTO:
        board = Board(project_id=dto.project_id, name=dto.name)
        self._repo.save(board)

        # Инвалидация кеша
        self._cache.delete(project_boards_cache_key(dto.project_id))

        return self._to_dto(board)

    def get_board(self, board_id: UUID) -> BoardDTO:
        """Получить доску с кешированием."""
        cache_key = board_cache_key(board_id)

        cached = self._cache.get(cache_key)
        if cached:
            board_dict = json.loads(cached)
            return BoardDTO(**board_dict)

        board = self._repo.find_by_id(board_id)
        if not board:
            raise LookupError("Board not found")

        board_dto = self._to_dto(board)
        self._cache.set(cache_key, json.dumps(board_dto.__dict__, default=str))

        return board_dto

    def get_project_boards(self, project_id: UUID) -> list[BoardDTO]:
        """Получить доски проекта с кешированием."""
        cache_key = project_boards_cache_key(project_id)

        cached = self._cache.get(cache_key)
        if cached:
            boards_list = json.loads(cached)
            return [BoardDTO(**b) for b in boards_list]

        boards = self._repo.find_by_project_id(project_id)
        boards_dto = [self._to_dto(b) for b in boards]

        self._cache.set(cache_key, json.dumps([b.__dict__ for b in boards_dto], default=str))

        return boards_dto

    def delete_board(self, board_id: UUID) -> None:
        board = self._repo.find_by_id(board_id)
        if board:
            self._cache.delete(board_cache_key(board_id))
            self._cache.delete(project_boards_cache_key(board.project_id))
        self._repo.delete(board_id)

    def list_all(self) -> list[BoardDTO]:
        return [self._to_dto(b) for b in self._repo.list_all()]

    @staticmethod
    def _to_dto(board: Board) -> BoardDTO:
        return BoardDTO(
            id=board.id,
            project_id=board.project_id,
            name=board.name,
            created_at=board.created_at.isoformat(),
        )


class ColumnService:
    def __init__(self, repo: ColumnRepository):
        self._repo = repo
        self._cache = get_cache()

    def create_column(self, dto: CreateColumnDTO) -> ColumnDTO:
        column = Column(
            board_id=dto.board_id,
            name=dto.name,
            order=dto.order,
        )
        self._repo.save(column)

        # Инвалидация кеша
        self._cache.delete(board_columns_cache_key(dto.board_id))

        return self._to_dto(column)

    def get_column(self, column_id: UUID) -> ColumnDTO:
        """Получить колонку с кешированием."""
        cache_key = column_cache_key(column_id)

        cached = self._cache.get(cache_key)
        if cached:
            column_dict = json.loads(cached)
            return ColumnDTO(**column_dict)

        column = self._repo.find_by_id(column_id)
        if not column:
            raise LookupError("Column not found")

        column_dto = self._to_dto(column)
        self._cache.set(cache_key, json.dumps(column_dto.__dict__, default=str))

        return column_dto

    def get_board_columns(self, board_id: UUID) -> list[ColumnDTO]:
        """Получить колонки доски с кешированием."""
        cache_key = board_columns_cache_key(board_id)

        cached = self._cache.get(cache_key)
        if cached:
            columns_list = json.loads(cached)
            return [ColumnDTO(**c) for c in columns_list]

        columns = self._repo.find_by_board_id(board_id)
        columns_dto = [self._to_dto(c) for c in sorted(columns, key=lambda c: c.order)]

        self._cache.set(cache_key, json.dumps([c.__dict__ for c in columns_dto], default=str))

        return columns_dto

    def move_column(self, column_id: UUID, dto: MoveColumnDTO) -> ColumnDTO:
        column = self._repo.find_by_id(column_id)
        if not column:
            raise LookupError("Column not found")
        column.move_to(dto.new_order)
        self._repo.save(column)

        # Инвалидация кеша
        self._cache.delete(column_cache_key(column_id))
        self._cache.delete(board_columns_cache_key(column.board_id))

        return self._to_dto(column)

    def delete_column(self, column_id: UUID) -> None:
        column = self._repo.find_by_id(column_id)
        if column:
            self._cache.delete(column_cache_key(column_id))
            self._cache.delete(board_columns_cache_key(column.board_id))
        self._repo.delete(column_id)

    def list_all(self) -> list[ColumnDTO]:
        return [self._to_dto(c) for c in self._repo.list_all()]

    @staticmethod
    def _to_dto(column: Column) -> ColumnDTO:
        return ColumnDTO(
            id=column.id,
            board_id=column.board_id,
            name=column.name,
            order=column.order,
            created_at=column.created_at.isoformat(),
        )