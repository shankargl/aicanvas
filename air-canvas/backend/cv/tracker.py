"""
Fingertip Tracker

Extracts the index fingertip (landmark 8) from HandData, applies
smoothing filters, determines finger extension state, and produces
the final drawing coordinates sent to the frontend.

Pipeline:
   Raw landmarks → OneEuroFilter (x, y) → Finger state → Draw data

Finger state machine with hysteresis:
   IDLE ──(finger up for N frames)──→ DRAWING
   DRAWING ──(finger down for N frames)──→ IDLE
"""
import time

from backend.config.settings import settings
from backend.models.hand_data import HandData
from backend.utils.filters import OneEuroFilter
from backend.utils.geometry import mirror_x


class FingerTracker:
    """
    Tracks the index fingertip and determines whether the user is
    actively drawing based on finger extension.

    One instance is created per hand; use a single global instance
    since we only track one hand.
    """

    def __init__(self):
        # Separate filters for x and y to handle different noise profiles
        self._filter_x = OneEuroFilter(
            min_cutoff=settings.ONE_EURO_MIN_CUTOFF,
            beta=settings.ONE_EURO_BETA,
            d_cutoff=settings.ONE_EURO_D_CUTOFF,
        )
        self._filter_y = OneEuroFilter(
            min_cutoff=settings.ONE_EURO_MIN_CUTOFF,
            beta=settings.ONE_EURO_BETA,
            d_cutoff=settings.ONE_EURO_D_CUTOFF,
        )

        # Drawing state with hysteresis
        self.is_drawing = False
        self._finger_up_frames = 0
        self._finger_down_frames = 0
        self._hysteresis = settings.FINGER_UP_HYSTERESIS_FRAMES

        # Latest smoothed output
        self.last_x = 0.0
        self.last_y = 0.0
        self.last_drawing = False

    # ── Public API ────────────────────────────────────────────────

    def update(self, hand_data: HandData | None,
               timestamp: float | None = None) -> dict | None:
        """
        Process one frame of hand data.

        Args:
            hand_data: Detected hand (or None if no hand).
            timestamp: Optional timestamp (defaults to time.time()).

        Returns:
            dict with keys {x, y, drawing} ready for WebSocket broadcast,
            or None if no hand is detected.
        """
        if hand_data is None or len(hand_data.landmarks) < 21:
            self._on_hand_lost()
            return None

        now = timestamp or time.time()
        tip = hand_data.landmarks[8]    # INDEX_FINGER_TIP
        pip = hand_data.landmarks[6]    # INDEX_FINGER_PIP

        # 1. Apply smoothing to raw coordinates
        sx = self._filter_x(tip.x, now)
        sy = self._filter_y(tip.y, now)

        # 2. Determine finger extension state
        # In image coordinates, y increases downward.
        # When finger is raised: tip.y < pip.y (tip is above PIP).
        finger_extended = tip.y < pip.y
        self._update_drawing_state(finger_extended)

        # 3. Mirror X so coordinates match the mirrored video feed
        mx = mirror_x(sx)

        # 4. Store and return
        self.last_x = mx
        self.last_y = sy
        self.last_drawing = self.is_drawing

        return {
            "x": round(mx, 4),
            "y": round(sy, 4),
            "drawing": self.is_drawing,
        }

    def reset(self) -> None:
        """Reset filter state and drawing state (e.g. after hand loss)."""
        self._filter_x.reset()
        self._filter_y.reset()
        self.is_drawing = False
        self._finger_up_frames = 0
        self._finger_down_frames = 0

    # ── Internal ──────────────────────────────────────────────────

    def _update_drawing_state(self, finger_extended: bool) -> None:
        """
        State machine with hysteresis to prevent flickering at
        the extension threshold boundary.
        """
        if finger_extended:
            self._finger_up_frames += 1
            self._finger_down_frames = 0
            if (not self.is_drawing
                    and self._finger_up_frames >= self._hysteresis):
                self.is_drawing = True
        else:
            self._finger_down_frames += 1
            self._finger_up_frames = 0
            if (self.is_drawing
                    and self._finger_down_frames >= self._hysteresis):
                self.is_drawing = False

    def _on_hand_lost(self) -> None:
        """Called when no hand is detected in a frame."""
        if self.is_drawing:
            # End any in-progress stroke
            self.is_drawing = False
        self._finger_up_frames = 0
        self._finger_down_frames = 0
        # Do NOT reset filters immediately — the hand may reappear nearby
