import logging
from concurrent import futures
import grpc

from ..application.services import UserService
from ..application.dto import UserDTO
from ..infrastructure.repositories import PostgresUserRepository
from ..infrastructure.database import SessionLocal
from . import user_service_pb2
from . import user_service_pb2_grpc

logger = logging.getLogger(__name__)


class UserServiceServicer(user_service_pb2_grpc.UserServiceServicer):
    """gRPC-сервер для UserService"""

    def __init__(self, user_service: UserService):
        self._user_service = user_service

    def GetUser(self, request, context):
        try:
            from uuid import UUID
            user_dto = self._user_service.get_user(UUID(request.user_id))
            return user_service_pb2.GetUserResponse(
                user_id=str(user_dto.id),
                name=user_dto.name,
                email=user_dto.email,
                is_active=user_dto.is_active,
            )
        except LookupError:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details("User not found")
            return user_service_pb2.GetUserResponse()
        except Exception as e:
            logger.error("Ошибка в GetUser: %s", e)
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return user_service_pb2.GetUserResponse()


def start_grpc_server(host: str = "0.0.0.0", port: int = 50051):
    """Запустить gRPC-сервер в отдельном потоке"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))

    # Создаём сервис
    db = SessionLocal()
    repo = PostgresUserRepository(db)
    user_service = UserService(repo)

    user_service_pb2_grpc.add_UserServiceServicer_to_server(
        UserServiceServicer(user_service), server
    )

    server.add_insecure_port(f"{host}:{port}")
    server.start()
    logger.info("gRPC-сервер запущен на %s:%d", host, port)

    return server