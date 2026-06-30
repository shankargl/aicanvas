"""
Capture Service

Handles saving, listing, and retrieving canvas drawings as PNG files.
All files are stored in the `captures/` directory.
"""
import base64
import io
import os
from pathlib import Path
from datetime import datetime
from typing import List

from PIL import Image

from backend.config.settings import settings
from backend.utils.logger import logger


class CaptureService:
    """File I/O for canvas snapshots."""

    def __init__(self):
        self._captures_dir = Path(settings.CAPTURES_DIR)
        self._captures_dir.mkdir(parents=True, exist_ok=True)

    # ── Save ──────────────────────────────────────────────────────

    def save(self, filename: str | None = None, data_url: str = "") -> dict:
        """
        Save a base64-encoded PNG data URL to disk.

        Args:
            filename: Desired filename (without extension).
                      Auto-generated from timestamp if empty.
            data_url: 'data:image/png;base64,...' string.

        Returns:
            {"url": "/captures/<filename>.png", "filename": "..."}
        """
        if not filename:
            filename = f"canvas_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        # Sanitise filename
        filename = "".join(c for c in filename if c.isalnum() or c in "_-")
        if not filename:
            filename = "canvas_untitled"

        filepath = self._captures_dir / f"{filename}.png"

        # Decode base64
        try:
            # Strip the data URL prefix if present
            if "," in data_url:
                _, b64_data = data_url.split(",", 1)
            else:
                b64_data = data_url

            image_bytes = base64.b64decode(b64_data)
            image = Image.open(io.BytesIO(image_bytes))
            image.save(filepath, "PNG")
            logger.info("Saved capture: %s", filepath)
        except Exception as exc:
            logger.error("Failed to save capture: %s", exc)
            raise

        return {
            "url": f"/captures/{filename}.png",
            "filename": f"{filename}.png",
        }

    # ── List ──────────────────────────────────────────────────────

    def list_captures(self) -> List[dict]:
        """Return metadata for all saved captures."""
        if not self._captures_dir.is_dir():
            return []

        files = []
        for f in sorted(self._captures_dir.iterdir(), key=os.path.getmtime, reverse=True):
            if f.suffix.lower() in (".png", ".jpg", ".jpeg"):
                files.append({
                    "filename": f.name,
                    "url": f"/captures/{f.name}",
                    "size_bytes": f.stat().st_size,
                    "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat(),
                })
        return files

    # ── Delete ────────────────────────────────────────────────────

    def delete(self, filename: str) -> bool:
        """Delete a single capture file. Returns True on success."""
        # Prevent path traversal
        safe_name = Path(filename).name
        filepath = self._captures_dir / safe_name
        if filepath.is_file():
            filepath.unlink()
            logger.info("Deleted capture: %s", filepath)
            return True
        return False


capture_service = CaptureService()
