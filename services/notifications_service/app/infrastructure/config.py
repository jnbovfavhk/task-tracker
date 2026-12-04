import os


class Settings:
    """Настройки приложения"""

    # PostgreSQL
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://tasktracker:secret123@postgres:5432/notifications_db"
    )

    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/4")
    REDIS_CACHE_TTL: int = int(os.getenv("REDIS_CACHE_TTL", "300"))

    RABBITMQ_URL: str = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/%2F")
    RABBITMQ_QUEUE: str = os.getenv("RABBITMQ_QUEUE", "task_events")

settings = Settings()