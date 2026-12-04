import json
from typing import Optional
from uuid import UUID
import redis
from .config import settings


class RedisCache:
    """Redis-клиент для кеширования."""

    def __init__(self):
        self._redis = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

    def get(self, key: str) -> Optional[str]:
        return self._redis.get(key)

    def set(self, key: str, value: str, ttl: Optional[int] = None) -> None:
        if ttl is None:
            ttl = settings.REDIS_CACHE_TTL
        self._redis.set(key, value, ex=ttl)

    def delete(self, key: str) -> None:
        self._redis.delete(key)


_cache_instance: Optional[RedisCache] = None


def get_cache() -> RedisCache:
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = RedisCache()
    return _cache_instance


def task_cache_key(task_id: UUID) -> str:
    return f"task:{task_id}"


def project_tasks_cache_key(project_id: UUID) -> str:
    return f"project:{project_id}:tasks"


def user_tasks_cache_key(user_id: UUID) -> str:
    return f"user:{user_id}:tasks"


def label_cache_key(label_id: UUID) -> str:
    return f"label:{label_id}"