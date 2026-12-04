from fastapi import FastAPI
from app.presentation.routers import projects_router, boards_router, columns_router
from app.infrastructure.database import init_db

app = FastAPI(title="Projects Service", version="1.0")
app.include_router(projects_router)
app.include_router(boards_router)
app.include_router(columns_router)


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok", "service": "projects"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)