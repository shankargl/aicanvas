"""
Hand Detector — MediaPipe Hands Wrapper

Encapsulates the MediaPipe Hands solution and converts its output
into our internal HandData model. Also provides skeleton-drawing
utilities for the video frame overlay.
"""
import mediapipe as mp
import numpy as np

from backend.config.settings import settings
from backend.models.hand_data import HandData, LandmarkPoint
from backend.utils.logger import logger


# Pre-defined colour palette for the skeleton overlay (BGR)
_LANDMARK_COLOUR = (0, 255, 255)       # Yellow
_CONNECTION_COLOUR = (255, 255, 255)   # White
_LANDMARK_RADIUS = 4
_CONNECTION_THICKNESS = 2


class HandDetector:
    """
    Thin wrapper around MediaPipe Hands.

    Usage:
        detector = HandDetector()
        hand_data = detector.process(frame_rgb)
        if hand_data:
            detector.draw_skeleton(frame_bgr, hand_data)
    """

    def __init__(self):
        self._mp_hands = mp.solutions.hands
        self._mp_draw = mp.solutions.drawing_utils
        self._mp_styles = mp.solutions.drawing_styles

        self._hands = self._mp_hands.Hands(
            static_image_mode=False,                # tracking mode
            max_num_hands=settings.MP_MAX_NUM_HANDS,
            model_complexity=settings.MP_MODEL_COMPLEXITY,
            min_detection_confidence=settings.MP_MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=settings.MP_MIN_TRACKING_CONFIDENCE,
        )
        logger.info(
            "HandDetector initialised (complexity=%d, "
            "detection=%.2f, tracking=%.2f)",
            settings.MP_MODEL_COMPLEXITY,
            settings.MP_MIN_DETECTION_CONFIDENCE,
            settings.MP_MIN_TRACKING_CONFIDENCE,
        )

    # ── Public API ────────────────────────────────────────────────

    def process(self, frame_rgb: np.ndarray) -> HandData | None:
        """
        Run MediaPipe inference on an RGB frame.

        Args:
            frame_rgb: uint8 numpy array in RGB order.

        Returns:
            HandData if a hand was detected, else None.
        """
        results = self._hands.process(frame_rgb)

        if not results.multi_hand_landmarks:
            return None

        # We only track one hand (max_num_hands=1)
        landmarks_mp = results.multi_hand_landmarks[0]
        handedness_mp = (
            results.multi_handedness[0]
            if results.multi_handedness
            else None
        )

        # Convert MediaPipe landmarks to our model
        points = [
            LandmarkPoint(x=lm.x, y=lm.y, z=lm.z)
            for lm in landmarks_mp.landmark
        ]

        hand_data = HandData(
            landmarks=points,
            handedness=handedness_mp.classification[0].label if handedness_mp else "Unknown",
            confidence=handedness_mp.classification[0].score if handedness_mp else 0.0,
        )

        return hand_data

    # ── Drawing ───────────────────────────────────────────────────

    def draw_skeleton(self, frame_bgr: np.ndarray, hand_data: HandData) -> None:
        """
        Draw the hand skeleton overlay on a BGR frame (in-place).

        Args:
            frame_bgr: OpenCV BGR frame (modified in place).
            hand_data: HandData with valid landmarks.
        """
        h, w, _ = frame_bgr.shape

        # Convert normalised → pixel coordinates
        points_px = [
            (int(p.x * w), int(p.y * h))
            for p in hand_data.landmarks
        ]

        # Draw connections (bones)
        for connection in self._mp_hands.HAND_CONNECTIONS:
            start_idx, end_idx = connection
            cv_start = points_px[start_idx]
            cv_end = points_px[end_idx]
            cv2.line(frame_bgr, cv_start, cv_end,
                     _CONNECTION_COLOUR, _CONNECTION_THICKNESS)

        # Draw landmark dots
        for pt in points_px:
            cv2.circle(frame_bgr, pt, _LANDMARK_RADIUS,
                       _LANDMARK_COLOUR, -1)  # filled

    # ── Cleanup ───────────────────────────────────────────────────

    def close(self) -> None:
        """Release MediaPipe resources."""
        if self._hands:
            self._hands.close()
        logger.info("HandDetector closed.")


# Import here to avoid circular dependency (cv2 is not needed at class level)
import cv2
