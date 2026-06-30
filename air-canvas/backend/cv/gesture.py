"""
Gesture Recognition Engine

Analyses hand landmark positions to detect predefined gestures
used for canvas control commands.

Each gesture has:
  - A detection function that returns True/False from hand landmarks
  - A debounce counter (consecutive frames required to trigger)
  - A cooldown period after firing

Priority ordering prevents ambiguous detections (e.g. a fist
should not also trigger "thumbs up" if the thumb happens to point up).
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Callable, Optional

from backend.config.settings import settings
from backend.models.hand_data import HandData, LandmarkPoint
from backend.utils.geometry import distance
from backend.utils.logger import logger


# ── Gesture Enum ────────────────────────────────────────────────

class Gesture(Enum):
    NONE = ""
    INDEX_UP = "index_up"           # Drawing — handled by tracker
    INDEX_DOWN = "index_down"       # Idle — handled by tracker
    OPEN_PALM = "open_palm"         # Clear canvas (held for 1.5s)
    FIST = "fist"                   # Eraser mode
    VICTORY = "victory"             # Undo
    THUMBS_UP = "thumbs_up"         # Save drawing
    THREE_FINGERS = "three_fingers" # New canvas
    PINCH = "pinch"                 # Color picker (future)


# ── Gesture Config ──────────────────────────────────────────────

@dataclass
class GestureConfig:
    gesture: Gesture
    priority: int               # Higher = checked first
    hold_frames: int            # Frames held before trigger
    cooldown_frames: int        # Frames to ignore after trigger
    check_fn: Callable          # fn(landmarks) → bool


# ── Finger State Helpers ────────────────────────────────────────

def _is_extended(tip: LandmarkPoint, pip: LandmarkPoint) -> bool:
    """Tip is above PIP joint → finger is extended (raised)."""
    return tip.y < pip.y


def _is_folded(tip: LandmarkPoint, pip: LandmarkPoint) -> bool:
    """Tip is below PIP joint → finger is folded (closed)."""
    return tip.y > pip.y


def _tip_above(tip: LandmarkPoint, reference: LandmarkPoint) -> bool:
    return tip.y < reference.y


# ── Individual Gesture Checks ───────────────────────────────────

def _check_open_palm(landmarks: List[LandmarkPoint]) -> bool:
    """All 5 fingertips above their PIP joints → open palm."""
    checks = [
        _is_extended(landmarks[4], landmarks[3]),   # Thumb
        _is_extended(landmarks[8], landmarks[6]),   # Index
        _is_extended(landmarks[12], landmarks[10]), # Middle
        _is_extended(landmarks[16], landmarks[14]), # Ring
        _is_extended(landmarks[20], landmarks[18]), # Pinky
    ]
    return all(checks)


def _check_fist(landmarks: List[LandmarkPoint]) -> bool:
    """All 4 fingers folded (tips below PIPs) + thumb folded or neutral."""
    checks = [
        _is_folded(landmarks[8], landmarks[6]),    # Index
        _is_folded(landmarks[12], landmarks[10]),  # Middle
        _is_folded(landmarks[16], landmarks[14]),  # Ring
        _is_folded(landmarks[20], landmarks[18]),  # Pinky
    ]
    return all(checks)


def _check_victory(landmarks: List[LandmarkPoint]) -> bool:
    """Index + middle extended, ring + pinky folded."""
    return (
        _is_extended(landmarks[8], landmarks[6]) and
        _is_extended(landmarks[12], landmarks[10]) and
        _is_folded(landmarks[16], landmarks[14]) and
        _is_folded(landmarks[20], landmarks[18])
    )


def _check_thumbs_up(landmarks: List[LandmarkPoint]) -> bool:
    """Thumb extended (tip above IP), all other fingers folded."""
    return (
        _is_extended(landmarks[4], landmarks[3]) and  # Thumb up
        _is_folded(landmarks[8], landmarks[6]) and
        _is_folded(landmarks[12], landmarks[10]) and
        _is_folded(landmarks[16], landmarks[14]) and
        _is_folded(landmarks[20], landmarks[18])
    )


def _check_three_fingers(landmarks: List[LandmarkPoint]) -> bool:
    """Index + middle + ring extended, pinky folded."""
    return (
        _is_extended(landmarks[8], landmarks[6]) and
        _is_extended(landmarks[12], landmarks[10]) and
        _is_extended(landmarks[16], landmarks[14]) and
        _is_folded(landmarks[20], landmarks[18])
    )


def _check_pinch(landmarks: List[LandmarkPoint]) -> bool:
    """Thumb tip and index tip close together."""
    d = distance(
        landmarks[4].x, landmarks[4].y,
        landmarks[8].x, landmarks[8].y,
    )
    return d < 0.04   # Normalised distance threshold


# ── Gesture Registry ────────────────────────────────────────────

GESTURE_REGISTRY: List[GestureConfig] = [
    # Highest priority first
    GestureConfig(Gesture.PINCH,         100, 3,  60,  _check_pinch),
    GestureConfig(Gesture.OPEN_PALM,     90,  45, 120, _check_open_palm),   # ~1.5s hold
    GestureConfig(Gesture.FIST,          80,  5,  30,  _check_fist),
    GestureConfig(Gesture.THUMBS_UP,     70,  8,  120, _check_thumbs_up),
    GestureConfig(Gesture.THREE_FINGERS, 60,  5,  60,  _check_three_fingers),
    GestureConfig(Gesture.VICTORY,       50,  5,  60,  _check_victory),
]


# ── Recogniser ──────────────────────────────────────────────────

class GestureRecogniser:
    """
    Stateful gesture recogniser with per-gesture debounce and cooldown.

    Call `update(hand_data)` every frame. When a gesture is recognised
    and confirmed (held long enough), the `active_gesture` property
    is set and a `gesture` message should be broadcast.
    """

    def __init__(self):
        # Per-gesture state: count of consecutive frames the gesture was True
        self._counters: dict = {g.gesture: 0 for g in GESTURE_REGISTRY}
        self._cooldowns: dict = {g.gesture: 0 for g in GESTURE_REGISTRY}

        self.active_gesture: Gesture = Gesture.NONE
        self.last_active_gesture: Gesture = Gesture.NONE

    def update(self, hand_data: HandData | None) -> Gesture:
        """
        Process a frame of hand data.

        Returns the recognised Gesture (or Gesture.NONE).
        The caller should broadcast the result only when it changes.
        """
        self.last_active_gesture = self.active_gesture
        self.active_gesture = Gesture.NONE

        if hand_data is None or len(hand_data.landmarks) < 21:
            self._tick_cooldowns()
            return Gesture.NONE

        landmarks = hand_data.landmarks

        # Decrement all cooldowns
        self._tick_cooldowns()

        # Check gestures in priority order
        for config in GESTURE_REGISTRY:
            if self._cooldowns[config.gesture] > 0:
                continue  # Gesture is cooling down after trigger

            detected = config.check_fn(landmarks)

            if detected:
                self._counters[config.gesture] += 1
                if self._counters[config.gesture] >= config.hold_frames:
                    # Gesture confirmed!
                    self.active_gesture = config.gesture
                    self._cooldowns[config.gesture] = config.cooldown_frames
                    self._reset_counters()
                    logger.debug("Gesture: %s", config.gesture.value)
                    break
            else:
                self._counters[config.gesture] = 0

        # If no gesture matches, ensure all counters eventually reset
        if self.active_gesture == Gesture.NONE:
            for config in GESTURE_REGISTRY:
                if not config.check_fn(landmarks):
                    self._counters[config.gesture] = 0

        return self.active_gesture

    def _tick_cooldowns(self) -> None:
        for g in self._cooldowns:
            if self._cooldowns[g] > 0:
                self._cooldowns[g] -= 1

    def _reset_counters(self) -> None:
        for g in self._counters:
            self._counters[g] = 0

    def reset(self) -> None:
        """Full reset (e.g. on hand loss)."""
        for g in self._counters:
            self._counters[g] = 0
        self.active_gesture = Gesture.NONE
        self.last_active_gesture = Gesture.NONE
