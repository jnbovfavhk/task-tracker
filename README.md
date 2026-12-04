# TaskTracker - микросервисное приложение

Система управления задачами на микросервисной архитектуре с DDD, чистой архитектурой, асинхронным взаимодействием через RabbitMQ + Outbox, синхронными gRPC-вызовами, JWT-авторизацией и CI/CD.

## Стек

- Python 3.12, FastAPI, SQLAlchemy 2.x
- PostgreSQL 16, Redis 7, RabbitMQ 3.13
- gRPC (protobuf), JWT (python-jose + bcrypt)
- Docker + Docker Compose, GitHub Actions, pytest

## Микросервисы

| Сервис | Назначение | Порт |
|---|---|---|
| `identity_service` | Пользователи, JWT, gRPC-сервер | 8001 |
| `projects_service` | Проекты, команды | 8002 |
| `tasks_service` | Задачи, метки, Outbox, оркестрация Saga | 8003 |
| `collaboration_service` | Комментарии, вложения | 8004 |
| `notifications_service` | Уведомления, RabbitMQ-consumer, gRPC-клиент | 8005 |

Каждый сервис имеет свою БД PostgreSQL 

## Запуск

```bash
docker-compose up --build
```

Swagger UI: `http://localhost:<порт>/docs` (8001–8005).
RabbitMQ Management: `http://localhost:15672` (guest/guest).

## Как выполнены задания

**1. Предметная область** - Task Tracker. 12 агрегатов (User, Project, Task, Label, Comment, Notification и др.) разделены на 5 ограниченных контекстов по признаку независимости доменной модели и темпа изменений.

**2. Микросервисы с REST API и чистой архитектурой.** 5 сервисов на FastAPI, 4 слоя в каждом, зависимости направлены внутрь, инфраструктура заменяема через интерфейсы.

**3. Docker Compose.** Каждый сервис в отдельном контейнере

**4. Redis.** Кеш в `tasks_service`: ключи `task:{id}`, `project:{id}:tasks`, `user:{id}:tasks`, инвалидация при изменении, TTL(время хранения данных в кеше) через конфиг.

**5. PostgreSQL.** У каждого сервиса своя БД, драйвер `psycopg[binary]`.

**6. Распределённая транзакция - оркестрация.** В `TaskService.create_task`: сохраняем задачу => вызываем notifications_service для уведомления пользователю о новой появившейся задаче => при сбое удаляем задачу (компенсация). Паттерн Saga с компенсацией.

**7. Transaction Outbox.** Чтобы событие не потерялось при падении сервиса, задача и запись о событии сохраняются в одной транзакции PostgreSQL (таблица `outbox_events`). Отдельный фоновый процесс раз в 5 секунд забирает необработанные события из этой таблицы и отправляет их в RabbitMQ.

**8. RabbitMQ.** Получив событие из Outbox, `tasks_service` публикует его в очередь `task_events`. `notifications_service` подписан на эту очередь - как только событие приходит, он создаёт уведомление для назначенного пользователя.  

**9. gRPC.** `notifications_service` => `identity_service` для получения имени пользователя при обработке события. Cервер на порту 50051. Результат - персонализированный заголовок уведомления: `"Алексей, вам назначена задача"`.

**10. JWT-авторизация.** Единый сервис `identity_service` выдаёт токен через `POST /auth/login`. Секрет `SECRET_KEY` — общая переменная окружения. Все защищённые эндпоинты в `tasks_service` проверяют токен через `HTTPBearer` + `get_current_user`. Пароли хешируются bcrypt.

**11. Тесты.** 15 тестов: 9 юнит-тестов (мок репозиториев, кеша, gRPC-клиента) + 6 интеграционных. Проверяют оркестрацию, компенсацию, JWT-защиту, создание/логин пользователя.

**12. CI/CD.** GitHub Actions (`.github/workflows/ci.yml`): два job'а поднимают PostgreSQL/Redis как service-containers, ставят зависимости, запускают `pytest tests/ -v`. Запускается при push в `main` и PR.

> По заданию требовался GitLab CI, но для завпуска тестов на GitLab требуется верификация по номеру телефона не из РФ. Реализовано в GitHub Actions с идентичной логикой.

## Структура проекта

    taskTracker/
    ├── .github/workflows/ci.yml
    ├── docker-compose.yml
    ├── proto/user_service.proto
    ├── init-db/init.sql
    └── services/
        ├── identity_service/
        ├── projects_service/
        ├── tasks_service/
        ├── collaboration_service/
        └── notifications_service/

Внутри каждого сервиса: `app/domain`, `app/application`, `app/infrastructure`, `app/presentation`, `tests/`, `Dockerfile`, `requirements.txt`.

## Тесты локально

    cd services/tasks_service && pytest tests/ -v
    cd ../identity_service && pytest tests/ -v

Итого: 15 passed, 0 warnings.

## Деплой

Приложение развёрнуто на удалённом сервере и доступно напрямую по IP:

- **Identity**: http://136.234.238.30:8001/docs
- **Projects**: http://136.234.238.30:8002/docs
- **Tasks**: http://136.234.238.30:8003/docs
- **Collaboration**: http://136.234.238.30:8004/docs
- **Notifications**: http://136.234.238.30:8005/docs
- **RabbitMQ Management**: http://136.234.238.30:15672 (guest/guest)