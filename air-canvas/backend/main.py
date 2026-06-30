"""
Air Canvas — FastAPI Server Entry Point

Starts the HTTP server, mounts static frontend files,
registers the WebSocket endpoint, and manages the application lifecycle.
"""
import asyncio
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.config.settings import settings
from backend.websocket.handler import handler
from backend.websocket.manager import manager
from backend.cv.camera import CameraManager
from backend.cv.processor import FrameProcessor
from backend.api.routes import router as api_router
from backend.utils.logger import logger


# ── Globals (set during startup) ──────────────────────────────────

camera: CameraManager | None = None
processor: FrameProcessor | None = None


# ── Lifecycle ───────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown hooks."""
    logger.info("Air Canvas server starting ...")

    # Ensure captures directory exists
    Path(settings.CAPTURES_DIR).mkdir(parents=True, exist_ok=True)

    # Start camera and CV pipeline
    global camera, processor
    camera = CameraManager()
    camera_started = camera.start()
    if camera_started:
        processor = FrameProcessor(camera, manager)
        processor.start(asyncio.get_event_loop())
    else:
        logger.warning("No camera detected — CV pipeline disabled.")

    yield

    # Shutdown
    if processor:
        processor.stop()
    if camera:
        camera.stop()
    logger.info("Air Canvas server stopped.")


# ── App Initialisation ─────────────────────────────────────────────

app = FastAPI(
    title="Air Canvas",
    description="Virtual Hand Writing Board — draw in the air with your finger",
    version="0.1.0",
    lifespan=lifespan,
)


# ── Static Files (frontend + captures) ─────────────────────────────

static_path = Path(settings.STATIC_DIR).resolve()
if static_path.is_dir():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

captures_path = Path(settings.CAPTURES_DIR).resolve()
captures_path.mkdir(parents=True, exist_ok=True)
app.mount("/captures", StaticFiles(directory=str(captures_path)), name="captures")


# ── API Router ─────────────────────────────────────────────────────

app.include_router(api_router)


# ── WebSocket Endpoint ─────────────────────────────────────────────

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    """Single WebSocket endpoint for all real-time communication."""
    await handler.handle_connection(ws)


# ── SPA Fallback ───────────────────────────────────────────────────

@app.get("/")
async def serve_index():
    """Serve the single-page application."""
    index_path = static_path / "index.html"
    if index_path.is_file():
        return FileResponse(str(index_path))
    return {"error": "Frontend not built yet"}


# ── Main Entry ─────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD,
    )
