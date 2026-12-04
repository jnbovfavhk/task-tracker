from uuid import UUID
from sqlalchemy.orm import Session
from ..domain.entities import User
from ..domain.repositories import UserRepository
from .models import UserORM


class PostgresUserRepository(UserRepository):
    """PostgreSQL"""

    def __init__(self, db: Session):
        self._db = db

    def save(self, user: User) -> None:
        """Сохранить или обновить пользователя"""
        # Проверяем, существует ли пользователь
        existing = self._db.query(UserORM).filter(UserORM.id == user.id).first()

        if existing:
            # Обновляем существующего
            existing.email = user.email
            existing.name = user.name
            existing.password_hash = user.password_hash
            existing.is_active = user.is_active
            existing.updated_at = user.updated_at
        else:
            # Создаём нового
            user_orm = UserORM(
                id=user.id,
                email=user.email,
                name=user.name,
                password_hash=user.password_hash,
                is_active=user.is_active,
                created_at=user.created_at,
                updated_at=user.updated_at,
            )
            self._db.add(user_orm)

        self._db.commit()

    def find_by_id(self, user_id: UUID) -> User | None:
        """Найти пользователя по ID"""
        user_orm = self._db.query(UserORM).filter(UserORM.id == user_id).first()
        if not user_orm:
            return None

        return User(
            id=user_orm.id,
            email=user_orm.email,
            name=user_orm.name,
            password_hash=user_orm.password_hash,
            is_active=user_orm.is_active,
            created_at=user_orm.created_at,
            updated_at=user_orm.updated_at,
        )

    def find_by_email(self, email: str) -> User | None:
        """Найти пользователя по email"""
        user_orm = self._db.query(UserORM).filter(UserORM.email == email).first()
        if not user_orm:
            return None

        return User(
            id=user_orm.id,
            email=user_orm.email,
            name=user_orm.name,
            password_hash=user_orm.password_hash,
            is_active=user_orm.is_active,
            created_at=user_orm.created_at,
            updated_at=user_orm.updated_at,
        )

    def delete(self, user_id: UUID) -> None:
        """Удалить пользователя."""
        self._db.query(UserORM).filter(UserORM.id == user_id).delete()
        self._db.commit()

    def list_all(self) -> list[User]:
        """Получить всех пользователей."""
        users_orm = self._db.query(UserORM).all()

        return [
            User(
                id=u.id,
                email=u.email,
                name=u.name,
                password_hash=u.password_hash,
                is_active=u.is_active,
                created_at=u.created_at,
                updated_at=u.updated_at,
            )
            for u in users_orm
        ]