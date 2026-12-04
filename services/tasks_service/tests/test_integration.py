import pytest
from unittest.mock import patch, MagicMock
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.presentation.routers import tasks_router


@pytest.fixture
def client():
    """Создаём мини-приложение с роутером задач, мокаем все зависимости."""
    with patch("app.application.services.get_cache") as mock_cache, \
            patch("app.infrastructure.external_client.get_notification_client") as mock_notify, \
            patch("app.presentation.routers.get_task_service") as mock_service:
        # Настраиваем mock кеша
        mock_cache.return_value.get.return_value = None
        mock_cache.return_value.set.return_value = None
        mock_cache.return_value.delete.return_value = None

        # Мокаем сервис, чтобы не обращаться к БД
        mock_service.return_value = MagicMock()

        app = FastAPI()
        app.include_router(tasks_router)
        yield TestClient(app)


def test_create_task_unauthorized(client):
    """Без токена — 401/403."""
    response = client.post(
        "/tasks/async",
        json={
            "project_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "title": "Тест",
            "description": "",
            "priority": "medium",
            "assignee_id": None,
            "creator_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "due_date": None,
        },
    )
    assert response.status_code in (401, 403)


def test_get_task_unauthorized(client):
    """GET задачи без токена — 401/403."""
    response = client.get("/tasks/00000000-0000-0000-0000-000000000000")
    assert response.status_code in (401, 403)