from fastapi import FastAPI
from app.presentation.routers import router
from app.presentation.auth_router import auth_router
from app.infrastructure.database import init_db
from app.infrastructure.grpc_server import start_grpc_server
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

app = FastAPI(title="Identity Service", version="1.0")
app.include_router(router)
app.include_router(auth_router)

grpc_server = None


@app.on_event("startup")
def startup_event():
    global grpc_server
    init_db()
    grpc_server = start_grpc_server(host="0.0.0.0", port=50051)
    logging.info("Identity Service запущен")


@app.on_event("shutdown")
def shutdown_event():
    if grpc_server:
        grpc_server.stop(0)
        logging.info("gRPC-сервер остановлен")


@app.get("/health")
def health():
    return {"status": "ok", "service": "identity"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)