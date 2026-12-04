import pytest
from unittest.mock import MagicMock
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.presentation.routers import router, get_user_service as gus_routers
from app.presentation.auth_router import auth_router, get_user_service as gus_auth
from app.application.services import UserService
from app.application.auth import get_password_hash


@pytest.fixture
def client():
    """Мини-приложение identity_service с мок-репозиторием вместо БД."""
    store = {}
    mock_repo = MagicMock()
    mock_repo.save.side_effect = lambda user: store.__setitem__(str(user.id), user)
    mock_repo.find_by_email.side_effect = lambda email: next(
        (u for u in store.values() if u.email == email), None
    )
    mock_repo.find_by_id.side_effect = lambda uid: store.get(str(uid))
    mock_service = UserService(mock_repo)

    app = FastAPI()
    app.include_router(router)
    app.include_router(auth_router)

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "identity"}

    app.dependency_overrides[gus_routers] = lambda: mock_service
    app.dependency_overrides[gus_auth] = lambda: mock_service

    yield TestClient(app)
    app.dependency_overrides.clear()


def test_create_user(client):
    response = client.post(
        "/users",
        json={"email": "new@example.com", "name": "Новый", "password": "secret"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@example.com"
    assert data["name"] == "Новый"


def test_login_success(client):
    client.post(
        "/users",
        json={"email": "login@example.com", "name": "Логин", "password": "secret123"},
    )
    response = client.post(
        "/auth/login",
        json={"email": "login@example.com", "password": "secret123"},
    )
    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post(
        "/users",
        json={"email": "wrong@example.com", "name": "Тест", "password": "secret123"},
    )
    response = client.post(
        "/auth/login",
        json={"email": "wrong@example.com", "password": "wrong"},
    )
    assert response.status_code == 401


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"