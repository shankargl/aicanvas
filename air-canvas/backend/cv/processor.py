"""
Frame Processing Pipeline

Runs in a dedicated background thread:
  1. Captures frames from CameraManager
  2. Runs MediaPipe hand detection on every Nth frame
  3. Draws skeleton overlay on the frame
  4. Encodes frame as JPEG → base64
  5. Broadcasts video frame + landmark data via WebSocket

Uses asyncio.run_coroutine_threadsafe to bridge the sync CV thread
with the async WebSocket layer.
"""
import asyncio
import base64
import threading
import time

import cv2

from backend.config.settings import settings
from backend.cv.detector import HandDetector
from backend.cv.tracker import FingerTracker
from backend.cv.gesture import GestureRecogniser, Gesture
from backend.utils.logger import logger


class FrameProcessor:
    """
    Orchestrates the CV pipeline on a background thread.

    Constructor receives references to the CameraManager and the
    WebSocket ConnectionManager so it can produce and broadcast frames.
    """

    def __init__(self, camera, ws_manager):
        self._camera = camera
        self._ws_manager = ws_manager
        self._detector = HandDetector()
        self._tracker = FingerTracker()
        self._gesture = GestureRecogniser()

        self._running = False
        self._thread: threading.Thread | None = None
        self._loop: asyncio.AbstractEventLoop | None = None

        # Statistics
        self.fps = 0.0
        self.frames_processed = 0
        self.hand_detected = False

    # ── Lifecycle ─────────────────────────────────────────────────

    def start(self, loop: asyncio.AbstractEventLoop) -> None:
        """
        Begin capturing and processing in a daemon thread.

        Args:
            loop: The main asyncio event loop (for thread-safe coroutine calls).
        """
        if self._running:
            return

        self._loop = loop
        self._running = True
        self._thread = threading.Thread(target=self._run, daemon=True, name="cv-pipeline")
        self._thread.start()
        logger.info("Frame processor started.")

    def stop(self) -> None:
        """Signal the processor to stop, wait for the thread, release detector."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=3.0)
            self._thread = None
        self._detector.close()
        logger.info("Frame processor stopped.")

    # ── Internal Pipeline ─────────────────────────────────────────

    def _run(self) -> None:
        """
        Main loop — runs on the background thread.

        Pipeline steps per iteration:
          1. Capture frame (BGR)
          2. Convert to RGB → run MediaPipe detection (skip every Nth frame)
          3. If hand detected: draw skeleton on frame, cache landmarks
          4. Encode frame as JPEG → base64
          5. Broadcast frame + landmark data via WebSocket
          6. Sleep to maintain target FPS
        """
        frame_interval = 1.0 / settings.TARGET_FPS
        frame_counter = 0
        last_fps_log = time.time()
        encode_time = 0.0

        # Cached hand data to re-send between detection frames
        last_hand_data = None

        while self._running:
            start_time = time.time()

            # ── 1. Capture ────────────────────────────────────────
            ret, frame = self._camera.read()
            if not ret:
                time.sleep(0.01)
                continue

            frame_counter += 1
            display_frame = frame.copy()
            hand_data = None

            # ── 2. Hand Detection (run every Nth frame) ──────────
            if frame_counter % (settings.FRAME_SKIP_COUNT + 1) == 0:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                hand_data = self._detector.process(frame_rgb)

                if hand_data:
                    last_hand_data = hand_data
                    self.hand_detected = True
                else:
                    # Only clear if detection actually ran
                    last_hand_data = None
                    self.hand_detected = False

            # ── 3. Draw skeleton on frame ─────────────────────────
            if last_hand_data is not None:
                self._detector.draw_skeleton(display_frame, last_hand_data)

            # ── 4. Encode as JPEG ────────────────────────────────
            encode_start = time.time()
            success, buffer = cv2.imencode(
                ".jpg", display_frame,
                [cv2.IMWRITE_JPEG_QUALITY, settings.JPEG_QUALITY],
            )
            if not success:
                continue

            b64_str = base64.b64encode(buffer).decode("utf-8")
            encode_time = time.time() - encode_start

            # ── 5. Run tracker (smoothing + finger state) ─────────
            draw_data = self._tracker.update(last_hand_data)

            # ── 6. Run gesture recognition ─────────────────────────
            detected_gesture = self._gesture.update(last_hand_data)
            gesture_triggered = (
                detected_gesture != Gesture.NONE
                and detected_gesture != self._gesture.last_active_gesture
            )

            # ── 7. Broadcast via WebSocket ─────────────────────────
            if self._ws_manager.active_count > 0 and self._loop and not self._loop.is_closed():
                loop = self._loop

                # Always send the video frame
                coro = self._ws_manager.broadcast({"type": "frame", "data": b64_str})
                asyncio.run_coroutine_threadsafe(coro, loop)

                # Send landmark data when available
                if last_hand_data is not None:
                    lm_coro = self._ws_manager.broadcast({
                        "type": "landmarks",
                        "data": last_hand_data.to_dict(),
                    })
                    asyncio.run_coroutine_threadsafe(lm_coro, loop)

                # Send smoothed drawing coordinates every frame
                if draw_data is not None:
                    draw_coro = self._ws_manager.broadcast({
                        "type": "draw",
                        **draw_data,
                    })
                    asyncio.run_coroutine_threadsafe(draw_coro, loop)
                elif last_hand_data is not None:
                    # Hand detected but tracker returned None (transient)
                    pass

                # Send gesture message when a new gesture is triggered
                if gesture_triggered:
                    gesture_coro = self._ws_manager.broadcast({
                        "type": "gesture",
                        "gesture": detected_gesture.value,
                    })
                    asyncio.run_coroutine_threadsafe(gesture_coro, loop)

                # Send periodic status update (every 10 frames)
                if frame_counter % 10 == 0:
                    status_coro = self._ws_manager.broadcast({
                        "type": "status",
                        "hand_detected": self.hand_detected,
                        "fps": round(self.fps, 1),
                    })
                    asyncio.run_coroutine_threadsafe(status_coro, loop)

            # ── 6. Frame rate control ──────────────────────────────
            elapsed = time.time() - start_time
            sleep_time = frame_interval - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

            # FPS log every 5 seconds
            self.frames_processed += 1
            if time.time() - last_fps_log >= 5.0:
                actual_fps = self.frames_processed / (time.time() - last_fps_log)
                logger.debug(
                    "Pipeline FPS: %.1f | encode: %.1fms | hand: %s",
                    actual_fps,
                    encode_time * 1000,
                    "yes" if self.hand_detected else "no",
                )
                self.fps = actual_fps
                self.frames_processed = 0
                last_fps_log = time.time()
