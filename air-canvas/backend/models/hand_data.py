"""
Hand Landmark Data Models

Defines type-safe structures for hand landmark data passed
between the CV pipeline, gesture recogniser, and WebSocket layer.
"""
from dataclasses import dataclass, field, asdict
from typing import List, Optional


@dataclass
class LandmarkPoint:
    """A single hand landmark with normalised coordinates."""
    x: float       # 0.0 – 1.0 (normalised image width)
    y: float       # 0.0 – 1.0 (normalised image height)
    z: float       # depth (roughly, 0 at palm, negative = closer to camera)


# MediaPipe hand landmark indices (commonly referenced)
LANDMARK_NAMES = [
    "WRIST",                    # 0
    "THUMB_CMC",                # 1
    "THUMB_MCP",                # 2
    "THUMB_IP",                 # 3
    "THUMB_TIP",                # 4
    "INDEX_FINGER_MCP",         # 5
    "INDEX_FINGER_PIP",         # 6
    "INDEX_FINGER_DIP",         # 7
    "INDEX_FINGER_TIP",         # 8
    "MIDDLE_FINGER_MCP",        # 9
    "MIDDLE_FINGER_PIP",        # 10
    "MIDDLE_FINGER_DIP",        # 11
    "MIDDLE_FINGER_TIP",        # 12
    "RING_FINGER_MCP",          # 13
    "RING_FINGER_PIP",          # 14
    "RING_FINGER_DIP",          # 15
    "RING_FINGER_TIP",          # 16
    "PINKY_MCP",                # 17
    "PINKY_PIP",                # 18
    "PINKY_DIP",                # 19
    "PINKY_TIP",                # 20
]


@dataclass
class HandData:
    """
    Full hand detection result for one hand.

    Contains all 21 landmarks plus metadata.
    The landmarks list always has exactly 21 entries (MediaPipe guarantee).
    """
    landmarks: List[LandmarkPoint] = field(default_factory=list)
    handedness: str = "Unknown"          # "Left" or "Right"
    confidence: float = 0.0

    def index_finger_tip(self) -> Optional[LandmarkPoint]:
        """Shortcut for the index fingertip (landmark 8)."""
        if len(self.landmarks) > 8:
            return self.landmarks[8]
        return None

    def to_dict(self) -> dict:
        """Serialisable dict for WebSocket transmission."""
        return {
            "landmarks": [[p.x, p.y, p.z] for p in self.landmarks],
            "handedness": self.handedness,
            "confidence": round(self.confidence, 4),
        }
