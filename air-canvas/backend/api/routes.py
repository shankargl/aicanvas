"""
REST API Routes

Provides HTTP endpoints for saving, listing, and retrieving
canvas captures, plus AI recognition endpoints.
"""
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from backend.config.settings import settings
from backend.api.schemas import (
    SaveRequest, SaveResponse,
    ListCapturesResponse, CaptureInfo,
    AiRecognitionRequest, AiRecognitionResponse,
)
from backend.services.capture_service import capture_service
from backend.services.ai_service import ai_service
from backend.utils.logger import logger

router = APIRouter(prefix="/api")


# ── Health ────────────────────────────────────────────────────────

@router.get("/health")
async def health():
    """Server health check."""
    return {"status": "ok"}


# ── Captures ──────────────────────────────────────────────────────

@router.post("/save", response_model=SaveResponse)
async def save_capture(req: SaveRequest):
    """Save a canvas drawing as a PNG file."""
    try:
        result = capture_service.save(filename=req.filename, data_url=req.data)
        return SaveResponse(**result)
    except Exception as exc:
        logger.error("Save failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/captures", response_model=ListCapturesResponse)
async def list_captures():
    """List all saved captures."""
    captures = capture_service.list_captures()
    return ListCapturesResponse(captures=[CaptureInfo(**c) for c in captures])


@router.get("/captures/{filename:path}")
async def get_capture(filename: str):
    """Serve a saved capture file."""
    safe_name = Path(filename).name
    filepath = Path(settings.CAPTURES_DIR) / safe_name
    if not filepath.is_file():
        raise HTTPException(status_code=404, detail="Capture not found")
    return FileResponse(str(filepath), media_type="image/png")


@router.delete("/captures/{filename:path}")
async def delete_capture(filename: str):
    """Delete a saved capture."""
    deleted = capture_service.delete(filename)
    if not deleted:
        raise HTTPException(status_code=404, detail="Capture not found")
    return {"status": "deleted"}


# ── AI Recognition ────────────────────────────────────────────────

@router.post("/ai/recognise", response_model=AiRecognitionResponse)
async def recognise_drawing(req: AiRecognitionRequest):
    """
    AI-powered recognition of shapes and handwriting from a
    canvas drawing.
    """
    try:
        result = ai_service.recognise(data_url=req.data)
        return AiRecognitionResponse(**result)
    except Exception as exc:
        logger.error("AI recognition failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc))
