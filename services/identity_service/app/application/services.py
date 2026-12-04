import hashlib
from uuid import UUID
from .dto import CreateUserDTO, UserDTO
from ..domain.entities import User
from ..domain.repositories import UserRepository
from .auth import get_password_hash, verify_password


class UserService:
    def __init__(self, repo: UserRepository):
        self._repo = repo

    def create_user(self, dto: CreateUserDTO) -> UserDTO:
        if self._repo.find_by_email(dto.email):
            raise ValueError("Email already registered")
        user = User(
            email=dto.email,
            name=dto.name,
            password_hash=get_password_hash(dto.password),
        )
        self._repo.save(user)
        return self._to_dto(user)

    def get_user(self, user_id: UUID) -> UserDTO:
        user = self._repo.find_by_id(user_id)
        if not user:
            raise LookupError("User not found")
        return self._to_dto(user)

    def list_users(self) -> list[UserDTO]:
        return [self._to_dto(u) for u in self._repo.list_all()]

    def delete_user(self, user_id: UUID) -> None:
        self._repo.delete(user_id)

    @staticmethod
    def _hash(password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def _to_dto(user: User) -> UserDTO:
        return UserDTO(
            id=user.id,
            email=user.email,
            name=user.name,
            is_active=user.is_active,
        )