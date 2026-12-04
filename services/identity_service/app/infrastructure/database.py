from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# URL базы данных из переменной окружения
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://tasktracker:secret123@postgres:5432/task_tracker_db"
)

# Создаём движок (engine) — подключение к БД
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# Фабрика сессий — для работы с БД
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей
Base = declarative_base()


def get_db():
    """
    Генератор сессий для FastAPI Depends.
    Автоматически закрывает сессию после запроса.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Создать таблицы в БД (если их нет)"""
    Base.metadata.create_all(bind=engine)