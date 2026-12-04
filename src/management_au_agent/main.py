"""FastAPI application entrypoint and lifecycle management."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncSession
import uvicorn

from management_au_agent.api.websocket import router as websocket_router
from management_au_agent.core.config import get_settings
from management_au_agent.core.logging import get_logger, setup_logging
from management_au_agent.database.connection import close_db, get_session, init_db
from management_au_agent.memory.manager import MemoryManager
from management_au_agent.monitoring.telemetry import configure_telemetry
from management_au_agent.schemas.meeting import MeetingCreate, MeetingRecord

logger = get_logger(__name__)
STATIC_DIR = Path(__file__).resolve().parents[2] / "static"


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize database, directories, and logging on startup."""
    settings = get_settings()
    setup_logging(settings.log_level)
    settings.ensure_directories()
    await init_db()
    logger.info("Started %s (%s)", settings.app_name, settings.app_env)
    try:
        yield
    finally:
        await close_db()
        logger.info("Shutdown complete")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.include_router(websocket_router)

    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    async def index() -> FileResponse:
        index_path = STATIC_DIR / "index.html"
        if not index_path.exists():
            raise HTTPException(status_code=404, detail="Static UI not found")
        return FileResponse(index_path)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "app": settings.app_name}

    @app.post("/api/meetings", response_model=MeetingRecord)
    async def create_meeting(
        payload: MeetingCreate,
        session: AsyncSession = Depends(get_session),
    ) -> MeetingRecord:
        manager = MemoryManager(session)
        return await manager.start_meeting(payload.title, payload.participants)

    @app.get("/api/meetings", response_model=list[MeetingRecord])
    async def list_meetings(
        session: AsyncSession = Depends(get_session),
    ) -> list[MeetingRecord]:
        manager = MemoryManager(session)
        return await manager.list_meetings()

    @app.get("/api/meetings/{meeting_id}", response_model=MeetingRecord)
    async def get_meeting(
        meeting_id: str,
        session: AsyncSession = Depends(get_session),
    ) -> MeetingRecord:
        manager = MemoryManager(session)
        record = await manager.get_meeting(meeting_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Meeting not found")
        return record

    configure_telemetry(app)
    return app


app = create_app()


def main() -> None:
    """Run the Uvicorn server using configured host and port."""
    settings = get_settings()
    uvicorn.run(
        "management_au_agent.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )


if __name__ == "__main__":
    main()

