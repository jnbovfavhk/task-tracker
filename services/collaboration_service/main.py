from fastapi import FastAPI
from app.presentation.routers import comments_router, attachments_router
from app.infrastructure.database import init_db

app = FastAPI(title="Collaboration Service", version="1.0")
app.include_router(comments_router)
app.include_router(attachments_router)


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok", "service": "collaboration"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)