import logging
from fastapi import FastAPI
from app.presentation.routers import tasks_router, labels_router
from app.infrastructure.database import init_db
from app.infrastructure.background_poller import OutboxPoller
import uvicorn

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

app = FastAPI(title="Tasks Service (Core Domain)", version="1.0")
app.include_router(tasks_router)
app.include_router(labels_router)

# Глобальный poller
poller = OutboxPoller(interval=5)


@app.on_event("startup")
def startup_event():
    init_db()
    poller.start()


@app.on_event("shutdown")
def shutdown_event():
    poller.stop()


@app.get("/health")
def health():
    return {"status": "ok", "service": "tasks"}


if __name__ == "__main__":

    uvicorn.run(app, host="0.0.0.0", port=8000)