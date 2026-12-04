import pytest
from unittest.mock import MagicMock
from uuid import uuid4

from app.application.services import UserService
from app.application.dto import CreateUserDTO


@pytest.fixture
def mock_repo():
    return MagicMock()


@pytest.fixture
def service(mock_repo):
    return UserService(mock_repo)


def test_create_user_success(service, mock_repo):
    """Успешное создание пользователя"""
    mock_repo.find_by_email.return_value = None

    dto = CreateUserDTO(email="test@example.com", name="Тест", password="secret")
    result = service.create_user(dto)

    mock_repo.save.assert_called_once()
    assert result.email == "test@example.com"
    assert result.name == "Тест"


def test_create_user_duplicate_email(service, mock_repo):
    """Попытка создать пользователя с существующим email"""
    mock_repo.find_by_email.return_value = MagicMock()

    dto = CreateUserDTO(email="test@example.com", name="Тест", password="secret")

    with pytest.raises(ValueError, match="Email already registered"):
        service.create_user(dto)

    mock_repo.save.assert_not_called()


def test_get_user_not_found(service, mock_repo):
    """Получение несуществующего пользователя"""
    mock_repo.find_by_id.return_value = None

    with pytest.raises(LookupError):
        service.get_user(uuid4())