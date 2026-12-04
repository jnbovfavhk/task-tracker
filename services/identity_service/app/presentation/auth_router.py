from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .schemas import LoginRequest, TokenResponse
from ..application.services import UserService
from ..application.auth import verify_password, create_access_token
from ..infrastructure.repositories import PostgresUserRepository
from ..infrastructure.database import get_db

auth_router = APIRouter(prefix="/auth", tags=["auth"])


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    repo = PostgresUserRepository(db)
    return UserService(repo)


@auth_router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, service: UserService = Depends(get_user_service)):
    user = service._repo.find_by_email(req.email)
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": str(user.id), "email": user.email})
    return TokenResponse(access_token=token)