from abc import ABC, abstractmethod
from uuid import UUID
from .entities import User


class UserRepository(ABC):
    """Интерфейс"""

    @abstractmethod
    def save(self, user: User) -> None: ...

    @abstractmethod
    def find_by_id(self, user_id: UUID) -> User | None: ...

    @abstractmethod
    def find_by_email(self, email: str) -> User | None: ...

    @abstractmethod
    def delete(self, user_id: UUID) -> None: ...

    @abstractmethod
    def list_all(self) -> list[User]: ...