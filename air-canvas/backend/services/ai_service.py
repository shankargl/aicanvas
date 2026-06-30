"""
AI Recognition Service

Provides shape recognition (via geometric feature analysis) and
handwriting prediction (rule-based fallback, extensible to ML).

All inference runs synchronously on the server; no external API calls.
"""
import io
from PIL import Image

from backend.utils.feature_extractor import (
    extract_contours,
    simplify_polygon,
    classify_shape,
)
from backend.utils.logger import logger


class AiService:
    """
    Lightweight recognition service that runs entirely on-device.

    Shape recognition uses geometric heuristics (no model file needed).
    Handwriting recognition is a stub ready for model integration.
    """

    def recognise(self, data_url: str) -> dict:
        """
        Analyse a canvas drawing and return recognised shapes and text.

        Args:
            data_url: 'data:image/png;base64,...' string.

        Returns:
            {"shapes": [...], "text": ""}
        """
        shapes = self._detect_shapes(data_url)
        text = self._recognise_text(data_url)

        return {
            "shapes": shapes,
            "text": text,
        }

    # ── Shape Recognition ────────────────────────────────────────

    def _detect_shapes(self, data_url: str) -> list:
        """
        Extract contours from the canvas and classify each as a shape.

        Returns list of {"shape": str, "confidence": float, "bounds": {...}}.
        """
        image = self._decode_image(data_url)
        if image is None:
            return []

        results = []
        try:
            contours = extract_contours(image)
            for pts in contours:
                # Simplify to get dominant vertices
                simplified = simplify_polygon(pts, epsilon=3.0)
                classification = classify_shape(simplified)
                if classification["confidence"] > 0.3:
                    # Add bounding box
                    xs = [p[0] for p in pts]
                    ys = [p[1] for p in pts]
                    classification["bounds"] = {
                        "x": min(xs),
                        "y": min(ys),
                        "width": max(xs) - min(xs),
                        "height": max(ys) - min(ys),
                    }
                    results.append(classification)
        except Exception as exc:
            logger.warning("Shape recognition error: %s", exc)

        return results

    # ── Handwriting Recognition (stub) ────────────────────────────

    def _recognise_text(self, data_url: str) -> str:
        """
        Placeholder for handwriting recognition.

        Current implementation returns an empty string.
        To integrate a real model (e.g. Tesseract or a CNN),
        replace the body of this method.
        """
        # TODO: Integrate OCR engine in Phase 8
        return ""

    # ── Helpers ───────────────────────────────────────────────────

    @staticmethod
    def _decode_image(data_url: str):
        """Decode a base64 data URL to a PIL Image."""
        try:
            if "," in data_url:
                _, b64_data = data_url.split(",", 1)
            else:
                b64_data = data_url
            import base64
            image_bytes = base64.b64decode(b64_data)
            return Image.open(io.BytesIO(image_bytes))
        except Exception as exc:
            logger.warning("Failed to decode image: %s", exc)
            return None


ai_service = AiService()
