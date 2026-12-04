from uuid import UUID
from sqlalchemy.orm import Session
from ..domain.entities import Project, Board, Column
from ..domain.repositories import ProjectRepository, BoardRepository, ColumnRepository
from .models import ProjectORM, BoardORM, ColumnORM


class PostgresProjectRepository(ProjectRepository):
    """PostgreSQL реализация репозитория проектов."""

    def __init__(self, db: Session):
        self._db = db

    def save(self, project: Project) -> None:
        existing = self._db.query(ProjectORM).filter(ProjectORM.id == project.id).first()

        if existing:
            existing.name = project.name
            existing.description = project.description
            existing.owner_id = project.owner_id
            existing.updated_at = project.updated_at
        else:
            project_orm = ProjectORM(
                id=project.id,
                name=project.name,
                description=project.description,
                owner_id=project.owner_id,
                created_at=project.created_at,
                updated_at=project.updated_at,
            )
            self._db.add(project_orm)

        self._db.commit()

    def find_by_id(self, project_id: UUID) -> Project | None:
        project_orm = self._db.query(ProjectORM).filter(ProjectORM.id == project_id).first()

        if not project_orm:
            return None

        return Project(
            id=project_orm.id,
            name=project_orm.name,
            description=project_orm.description,
            owner_id=project_orm.owner_id,
            created_at=project_orm.created_at,
            updated_at=project_orm.updated_at,
        )

    def find_by_owner_id(self, owner_id: UUID) -> list[Project]:
        projects_orm = self._db.query(ProjectORM).filter(ProjectORM.owner_id == owner_id).all()

        return [
            Project(
                id=p.id,
                name=p.name,
                description=p.description,
                owner_id=p.owner_id,
                created_at=p.created_at,
                updated_at=p.updated_at,
            )
            for p in projects_orm
        ]

    def delete(self, project_id: UUID) -> None:
        self._db.query(ProjectORM).filter(ProjectORM.id == project_id).delete()
        self._db.commit()

    def list_all(self) -> list[Project]:
        projects_orm = self._db.query(ProjectORM).all()

        return [
            Project(
                id=p.id,
                name=p.name,
                description=p.description,
                owner_id=p.owner_id,
                created_at=p.created_at,
                updated_at=p.updated_at,
            )
            for p in projects_orm
        ]


class PostgresBoardRepository(BoardRepository):
    """PostgreSQL реализация репозитория досок."""

    def __init__(self, db: Session):
        self._db = db

    def save(self, board: Board) -> None:
        existing = self._db.query(BoardORM).filter(BoardORM.id == board.id).first()

        if existing:
            existing.name = board.name
        else:
            board_orm = BoardORM(
                id=board.id,
                project_id=board.project_id,
                name=board.name,
                created_at=board.created_at,
            )
            self._db.add(board_orm)

        self._db.commit()

    def find_by_id(self, board_id: UUID) -> Board | None:
        board_orm = self._db.query(BoardORM).filter(BoardORM.id == board_id).first()

        if not board_orm:
            return None

        return Board(
            id=board_orm.id,
            project_id=board_orm.project_id,
            name=board_orm.name,
            created_at=board_orm.created_at,
        )

    def find_by_project_id(self, project_id: UUID) -> list[Board]:
        boards_orm = self._db.query(BoardORM).filter(BoardORM.project_id == project_id).all()

        return [
            Board(
                id=b.id,
                project_id=b.project_id,
                name=b.name,
                created_at=b.created_at,
            )
            for b in boards_orm
        ]

    def delete(self, board_id: UUID) -> None:
        self._db.query(BoardORM).filter(BoardORM.id == board_id).delete()
        self._db.commit()

    def list_all(self) -> list[Board]:
        boards_orm = self._db.query(BoardORM).all()

        return [
            Board(
                id=b.id,
                project_id=b.project_id,
                name=b.name,
                created_at=b.created_at,
            )
            for b in boards_orm
        ]


class PostgresColumnRepository(ColumnRepository):
    """PostgreSQL реализация репозитория колонок."""

    def __init__(self, db: Session):
        self._db = db

    def save(self, column: Column) -> None:
        existing = self._db.query(ColumnORM).filter(ColumnORM.id == column.id).first()

        if existing:
            existing.name = column.name
            existing.order = column.order
        else:
            column_orm = ColumnORM(
                id=column.id,
                board_id=column.board_id,
                name=column.name,
                order=column.order,
                created_at=column.created_at,
            )
            self._db.add(column_orm)

        self._db.commit()

    def find_by_id(self, column_id: UUID) -> Column | None:
        column_orm = self._db.query(ColumnORM).filter(ColumnORM.id == column_id).first()

        if not column_orm:
            return None

        return Column(
            id=column_orm.id,
            board_id=column_orm.board_id,
            name=column_orm.name,
            order=column_orm.order,
            created_at=column_orm.created_at,
        )

    def find_by_board_id(self, board_id: UUID) -> list[Column]:
        columns_orm = self._db.query(ColumnORM).filter(ColumnORM.board_id == board_id).all()

        return [
            Column(
                id=c.id,
                board_id=c.board_id,
                name=c.name,
                order=c.order,
                created_at=c.created_at,
            )
            for c in columns_orm
        ]

    def delete(self, column_id: UUID) -> None:
        self._db.query(ColumnORM).filter(ColumnORM.id == column_id).delete()
        self._db.commit()

    def list_all(self) -> list[Column]:
        columns_orm = self._db.query(ColumnORM).all()

        return [
            Column(
                id=c.id,
                board_id=c.board_id,
                name=c.name,
                order=c.order,
                created_at=c.created_at,
            )
            for c in columns_orm
        ]