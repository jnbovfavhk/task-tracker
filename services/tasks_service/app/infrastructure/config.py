import os


class Settings:
    """Настройки приложения."""

    # PostgreSQL
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://tasktracker:secret123@postgres:5432/tasks_db"
    )

    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/2")
    REDIS_CACHE_TTL: int = int(os.getenv("REDIS_CACHE_TTL", "300")) # 5 минут по умолчанию


settings = Settings()