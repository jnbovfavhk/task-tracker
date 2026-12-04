import logging
import grpc
from uuid import UUID
from typing import Optional

from . import user_service_pb2
from . import user_service_pb2_grpc

logger = logging.getLogger(__name__)


class IdentityServiceClient:
    """gRPC-клиент для вызова identity_service"""

    def __init__(self, host: str = "identity_service", port: int = 50051):
        self._channel = grpc.insecure_channel(f"{host}:{port}")
        self._stub = user_service_pb2_grpc.UserServiceStub(self._channel)

    def get_user_name(self, user_id: UUID) -> Optional[str]:
        """Получить имя пользователя по ID"""
        try:
            response = self._stub.GetUser(
                user_service_pb2.GetUserRequest(user_id=str(user_id))
            )
            if response.name:
                return response.name
            return None
        except grpc.RpcError as e:
            if e.code() == grpc.StatusCode.NOT_FOUND:
                logger.warning("Пользователь %s не найден", user_id)
                return None
            logger.error("Ошибка gRPC-вызова GetUser: %s", e)
            return None
        except Exception as e:
            logger.error("Неожиданная ошибка gRPC-вызова: %s", e)
            return None

    def close(self):
        """Закрыть канал"""
        self._channel.close()