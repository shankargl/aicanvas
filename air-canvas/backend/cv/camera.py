"""
Camera Manager

Wraps OpenCV VideoCapture with error handling, reconnection,
configurable resolution, and clean resource management.
"""
import cv2
import time
from threading import Lock

from backend.config.settings import settings
from backend.utils.logger import logger


class CameraError(Exception):
    """Raised when the camera cannot be opened or read."""


class CameraManager:
    """
    Thread-safe wrapper around a single webcam.

    Usage:
        cam = CameraManager()
        cam.start()
        ret, frame = cam.read()
        cam.stop()
    """

    def __init__(self):
        self._cap = None
        self._lock = Lock()
        self._device = settings.CAMERA_DEVICE
        self._width = settings.CAMERA_WIDTH
        self._height = settings.CAMERA_HEIGHT
        self._is_open = False

    # ── Lifecycle ─────────────────────────────────────────────────

    def start(self) -> bool:
        """
        Open the camera device and configure resolution.

        Returns True on success, False if camera is unavailable.
        """
        with self._lock:
            if self._is_open:
                return True

            logger.info(
                "Opening camera %d (%dx%d)...",
                self._device, self._width, self._height,
            )
            self._cap = cv2.VideoCapture(self._device)

            if not self._cap.isOpened():
                logger.error("Camera %d not found or inaccessible.", self._device)
                self._cap = None
                return False

            # Set desired resolution (may be ignored by some drivers)
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self._width)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self._height)
            # Prefer MJPG format for lower CPU
            self._cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))

            actual_w = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_h = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            logger.info("Camera opened — actual resolution: %dx%d", actual_w, actual_h)

            self._is_open = True
            return True

    def read(self):
        """
        Read the next frame.

        Returns (True, frame) on success, (False, None) on failure.
        If the camera was lost, attempts automatic reconnection.
        """
        with self._lock:
            if not self._cap or not self._is_open:
                return False, None

            ret, frame = self._cap.read()
            if not ret:
                logger.warning("Camera read failed — attempting reconnect...")
                self._reconnect()
                return False, None

            return True, frame

    def stop(self):
        """Release the camera resource."""
        with self._lock:
            if self._cap:
                self._cap.release()
                self._cap = None
            self._is_open = False
            logger.info("Camera released.")

    # ── Internal ──────────────────────────────────────────────────

    def _reconnect(self):
        """Close and re-open the camera."""
        if self._cap:
            self._cap.release()
        time.sleep(0.5)
        self._cap = cv2.VideoCapture(self._device)
        if self._cap and self._cap.isOpened():
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self._width)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self._height)
            self._is_open = True
            logger.info("Camera reconnected.")
        else:
            self._is_open = False
            logger.error("Camera reconnection failed.")

    @property
    def is_open(self) -> bool:
        return self._is_open

    def __del__(self):
        self.stop()
