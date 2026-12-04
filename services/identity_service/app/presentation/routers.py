from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from .schemas import CreateUserRequest, UserResponse
from ..application.services import UserService
from ..application.dto import CreateUserDTO
from ..infrastructure.repositories import PostgresUserRepository
from ..infrastructure.database import get_db


router = APIRouter(prefix="/users", tags=["users"])


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Создать UserService с PostgreSQL репозиторием."""
    repo = PostgresUserRepository(db)
    return UserService(repo)


@router.post("", response_model=UserResponse, status_code=201)
def create_user(
    req: CreateUserRequest,
    service: UserService = Depends(get_user_service),
):
    try:
        dto = CreateUserDTO(email=req.email, name=req.name, password=req.password)
        return service.create_user(dto)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=list[UserResponse])
def list_users(service: UserService = Depends(get_user_service)):
    return service.list_users()


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
):
    try:
        return service.get_user(user_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="User not found")


@router.delete("/{user_id}", status_code=204)
def delete_user(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
):
    service.delete_user(user_id)