"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.models  # noqa: F401 - ensures ORM models are registered on Base.metadata
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine, get_db
from app.routers import auth, bookings, events
from app.seed import seed_initial_data


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Initialize schema and seed initial data when running outside overridden test DBs."""
    if get_db not in application.dependency_overrides:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        try:
            seed_initial_data(db)
        finally:
            db.close()
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)


@app.get("/api/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Return service health status."""
    return {"status": "ok"}
