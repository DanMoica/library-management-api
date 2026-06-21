from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import init_db
from .routes import router as books_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize application resources during startup.

    Args:
        app: FastAPI application instance.
    """
    init_db()
    yield


app = FastAPI(title="Library Management API", lifespan=lifespan)
app.include_router(books_router)


@app.get("/health")
def health() -> dict:
    """Return the API health status.

    Returns:
        dict: Basic status payload.
    """
    return {"status": "ok"}
