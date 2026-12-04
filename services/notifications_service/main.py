from fastapi import FastAPI
from app.presentation.routers import router
from app.infrastructure.database import init_db
from app.infrastructure.rabbitmq_consumer import NotificationConsumer
import logging
import uvicorn

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

app = FastAPI(title="Notifications Service", version="1.0")
app.include_router(router)

consumer = NotificationConsumer()


@app.on_event("startup")
def startup_event():
    init_db()
    consumer.start()
    logging.info("Notifications Service запущен")


@app.on_event("shutdown")
def shutdown_event():
    consumer.stop()


@app.get("/health")
def health():
    return {"status": "ok", "service": "notifications"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)