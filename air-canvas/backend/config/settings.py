"""
Application Configuration
All tunable constants live here — no magic numbers anywhere in the codebase.
"""
import os


class Settings:
    # ── Server ──────────────────────────────────────────────────────────
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    RELOAD: bool = os.getenv("RELOAD", "true").lower() == "true"

    # ── Camera ──────────────────────────────────────────────────────────
    CAMERA_DEVICE: int = int(os.getenv("CAMERA_DEVICE", "0"))
    CAMERA_WIDTH: int = 640
    CAMERA_HEIGHT: int = 480
    CAMERA_FPS: int = 30

    # ── MediaPipe ───────────────────────────────────────────────────────
    MP_MODEL_COMPLEXITY: int = 0          # 0=lite, 1=full, 2=heavy
    MP_MIN_DETECTION_CONFIDENCE: float = 0.7
    MP_MIN_TRACKING_CONFIDENCE: float = 0.5
    MP_MAX_NUM_HANDS: int = 1

    # ── WebSocket ───────────────────────────────────────────────────────
    WS_HEARTBEAT_INTERVAL: int = 30       # seconds
    WS_MAX_CLIENTS: int = 10

    # ── Frame Encoding ──────────────────────────────────────────────────
    JPEG_QUALITY: int = 75                # 1-100, lower = faster encode
    FRAME_SKIP_COUNT: int = 2             # process every Nth frame for CV
    TARGET_FPS: int = 30

    # ── Smoothing ───────────────────────────────────────────────────────
    ONE_EURO_MIN_CUTOFF: float = 1.0
    ONE_EURO_BETA: float = 0.007
    ONE_EURO_D_CUTOFF: float = 1.0
    EMA_ALPHA: float = 0.4

    # ── Drawing Thresholds ──────────────────────────────────────────────
    FINGER_UP_HYSTERESIS_FRAMES: int = 3

    # ── Gesture Recognition ─────────────────────────────────────────────
    GESTURE_PINCH_THRESHOLD: float = 0.04       # Normalised finger distance
    GESTURE_OPEN_PALM_HOLD_FRAMES: int = 45     # ~1.5s at 30fps
    GESTURE_COOLDOWN_FRAMES: int = 60           # ~2s after any gesture fires

    # ── AI Recognition ──────────────────────────────────────────────────
    AI_SHAPE_SIMPLIFY_EPSILON: float = 3.0      # RDP simplification
    AI_SHAPE_MIN_CONTOUR_AREA: int = 50         # Ignore tiny marks
    AI_SHAPE_MIN_CONFIDENCE: float = 0.3        # Minimum to report

    # ── Paths ───────────────────────────────────────────────────────────
    STATIC_DIR: str = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "..", "frontend"
    )
    CAPTURES_DIR: str = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "..", "captures"
    )


settings = Settings()
