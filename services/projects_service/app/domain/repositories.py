from abc import ABC, abstractmethod
from uuid import UUID
from .entities import Project, Board, Column


class ProjectRepository(ABC):
    @abstractmethod
    def save(self, project: Project) -> None: ...

    @abstractmethod
    def find_by_id(self, project_id: UUID) -> Project | None: ...

    @abstractmethod
    def find_by_owner_id(self, owner_id: UUID) -> list[Project]: ...

    @abstractmethod
    def delete(self, project_id: UUID) -> None: ...

    @abstractmethod
    def list_all(self) -> list[Project]: ...


class BoardRepository(ABC):
    @abstractmethod
    def save(self, board: Board) -> None: ...

    @abstractmethod
    def find_by_id(self, board_id: UUID) -> Board | None: ...

    @abstractmethod
    def find_by_project_id(self, project_id: UUID) -> list[Board]: ...

    @abstractmethod
    def delete(self, board_id: UUID) -> None: ...

    @abstractmethod
    def list_all(self) -> list[Board]: ...


class ColumnRepository(ABC):
    @abstractmethod
    def save(self, column: Column) -> None: ...

    @abstractmethod
    def find_by_id(self, column_id: UUID) -> Column | None: ...

    @abstractmethod
    def find_by_board_id(self, board_id: UUID) -> list[Column]: ...

    @abstractmethod
    def delete(self, column_id: UUID) -> None: ...

    @abstractmethod
    def list_all(self) -> list[Column]: ...