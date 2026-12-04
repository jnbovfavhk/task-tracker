import pytest
from unittest.mock import MagicMock, patch
from uuid import uuid4

from app.application.services import TaskService
from app.application.dto import CreateTaskDTO
from app.domain.entities import TaskPriority


@pytest.fixture
def mock_repo():
    return MagicMock()


@pytest.fixture
def mock_cache():
    with patch("app.application.services.get_cache") as m:
        # Настраиваем mock так, чтобы get() возвращал None (кеш пуст)
        m.return_value.get.return_value = None
        yield m.return_value


@pytest.fixture
def service(mock_repo, mock_cache):
    return TaskService(mock_repo)


def test_create_task_success(service, mock_repo):
    """Тест успешного создания задачи без исполнителя"""
    project_id = uuid4()
    dto = CreateTaskDTO(
        project_id=project_id,
        title="Тест",
        description="Описание",
        priority=TaskPriority.HIGH,
        assignee_id=None,
        creator_id=uuid4(),
        due_date=None,
    )

    result = service.create_task(dto)

    mock_repo.save.assert_called_once()
    assert result.title == "Тест"


def test_create_task_with_orchestration_success(service, mock_repo):
    """Тест оркестрации: уведомление создано — задача сохраняется"""
    assignee_id = uuid4()
    dto = CreateTaskDTO(
        project_id=uuid4(),
        title="С уведомлением",
        description="",
        priority=TaskPriority.MEDIUM,
        assignee_id=assignee_id,
        creator_id=uuid4(),
        due_date=None,
    )

    with patch("app.infrastructure.external_client.get_notification_client") as mock_client:
        mock_client.return_value.create_notification.return_value = {"id": "ok"}
        result = service.create_task(dto)

    mock_repo.save.assert_called_once()
    mock_repo.delete.assert_not_called()
    # assignee_id в DTO — строка, сравниваем как строки
    assert result.assignee_id == str(assignee_id)


def test_create_task_compensation(service, mock_repo):
    """Тест компенсации: уведомление не создалось — задача удаляется"""
    dto = CreateTaskDTO(
        project_id=uuid4(),
        title="Сбой",
        description="",
        priority=TaskPriority.LOW,
        assignee_id=uuid4(),
        creator_id=uuid4(),
        due_date=None,
    )

    with patch("app.infrastructure.external_client.get_notification_client") as mock_client:
        mock_client.return_value.create_notification.return_value = None

        with pytest.raises(Exception):
            service.create_task(dto)

    mock_repo.save.assert_called_once()
    mock_repo.delete.assert_called_once()