/**
 * Air Canvas — Main Application Bootstrap
 *
 * Initialises all modules and wires them together.
 * This is the single entry point for the frontend.
 */
(function () {
  'use strict';

  // ── Server Configuration ──────────────────────────────────────
  const WS_PROTOCOL = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const WS_URL = `${WS_PROTOCOL}//${window.location.host}/ws`;

  // ── Module Instances ──────────────────────────────────────────
  const ws = new WebSocketClient(WS_URL);
  const renderer = new CanvasRenderer();
  const modal = new ModalController();
  const status = new StatusController();
  const toolbar = new ToolbarController(renderer, ws, modal);

  // ── FPS Management ────────────────────────────────────────────
  let lastFrameTime = 0;
  let animationId = null;

  /**
   * Main animation loop.
   * Runs at 60fps via requestAnimationFrame.
   * Ticks the status FPS counter each frame.
   */
  function animate(timestamp) {
    status.tick();
    animationId = requestAnimationFrame(animate);
  }

  // ── WebSocket Event Handlers ──────────────────────────────────

  // Connection status changes
  ws.onStatusChange = (connected) => {
    status.setConnected(connected);
  };

  // Incoming video frames
  ws.on('frame', (data) => {
    const img = new Image();
    img.onload = () => renderer.renderVideoFrame(img);
    img.src = 'data:image/jpeg;base64,' + data.data;
  });

  // Smoothed drawing coordinates from tracker (primary cursor + draw)
  ws.on('draw', (data) => {
    const canvas = renderer.drawCanvas;
    const x = data.x * canvas.width;
    const y = data.y * canvas.height;

    // Update cursor position with smoothed coordinates
    renderer.updateCursor(x, y, true);
    renderer._cursorVisible = true;

    if (data.drawing) {
      if (!renderer.isDrawing) {
        renderer.beginStroke(x, y);
        status.setMode('drawing');
      } else {
        renderer.addPoint(x, y);
      }
    } else {
      if (renderer.isDrawing) {
        renderer.endStroke();
        status.setMode('idle');
      }
    }
  });

  // Gesture commands from server-side gesture recognition
  ws.on('gesture', (data) => {
    switch (data.gesture) {
      case 'open_palm':
        // Use toolbar Clear button instead
        break;
      case 'fist':
        // Use toolbar Eraser button instead
        break;
      case 'victory':
        // Use toolbar Undo button instead
        break;
      case 'thumbs_up':
        // Use toolbar Save button instead
        break;
      case 'three_fingers':
        // Use toolbar Clear button instead
        break;
      case 'pinch':
        break;
    }
  });

  // Raw hand landmarks from MediaPipe (stored for gesture recognition, etc.)
  ws.on('landmarks', (data) => {
    const lm = data.data;
    if (!lm || !lm.landmarks || lm.landmarks.length < 21) return;
    renderer.lastLandmarks = lm.landmarks;
    status.setHandDetected(true);
  });

  // Hand detection status
  ws.on('status', (data) => {
    if (data.hand_detected !== undefined) {
      status.setHandDetected(data.hand_detected);
      if (!data.hand_detected) {
        // Hand lost → hide cursor and end any in-progress stroke
        renderer.updateCursor(0, 0, false);
        renderer._cursorVisible = false;
        if (renderer.isDrawing) {
          renderer.endStroke();
          status.setMode('idle');
        }
      }
    }
  });

  // Tool changes from server (synced across clients)
  ws.on('tool', (data) => {
    if (data.color) {
      renderer.brush.setColor(data.color);
    }
    if (data.size) {
      renderer.brush.setSize(data.size);
      renderer.updateCursorSize(data.size);
    }
    if (data.tool) {
      renderer.brush.setTool(data.tool);
    }
  });

  // ── Gesture Calibration (future) ──────────────────────────────
  ws.on('calibration', (data) => {
    // Handled by gesture/calibration.js in Phase 5
  });

  // ── Startup ───────────────────────────────────────────────────
  function init() {
    // Connect to server
    ws.connect();

    // Start animation loop
    animationId = requestAnimationFrame(animate);

    // Set initial brush size on cursor
    renderer.updateCursorSize(renderer.brush.size);

    // Set initial mode
    status.setMode('idle');
    status.setConnected(false);
  }

  // Boot when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
