/**
 * Air Canvas — Canvas Renderer Engine
 *
 * Manages the drawing canvas — stroke rendering, clear, undo/redo
 * restore, and video frame display on the secondary canvas.
 */
class CanvasRenderer {
  constructor() {
    // Drawing canvas (user strokes)
    this.drawCanvas = document.getElementById('draw-canvas');
    this.drawCtx = this.drawCanvas.getContext('2d');

    // Video canvas (webcam feed)
    this.videoCanvas = document.getElementById('video-canvas');
    this.videoCtx = this.videoCanvas.getContext('2d');

    // Cursor overlay
    this.cursor = document.getElementById('cursor-overlay');

    // State
    this.brush = new BrushManager();
    this.history = new HistoryManager(50);
    this.isDrawing = false;
    this.lastPoint = null;
    this.lastLandmarks = null;   // Latest 21 landmarks from server
    this._hasVideo = false;
    this._cursorVisible = false;
    this._initCanvas();

    // Resize handler
    window.addEventListener('resize', () => this._resize());
  }

  /** Initial canvas setup */
  _initCanvas() {
    this._resize();
    this._saveSnapshot();
  }

  /** Resize canvases to fill the wrapper */
  _resize() {
    const wrapper = document.getElementById('canvas-wrapper');
    const w = wrapper.clientWidth;
    const h = wrapper.clientHeight;

    [this.drawCanvas, this.videoCanvas].forEach(canvas => {
      canvas.width = w;
      canvas.height = h;
    });
  }

  /** Mark that video has been received (hides the placeholder) */
  setVideoReceived() {
    if (!this._hasVideo) {
      this._hasVideo = true;
      document.getElementById('canvas-wrapper').classList.add('has-video');
    }
  }

  /** Render a video frame from ImageBitmap or Image element */
  renderVideoFrame(imageSource) {
    const ctx = this.videoCtx;
    const canvas = this.videoCanvas;

    this.setVideoReceived();

    // Mirror the image horizontally for natural interaction
    ctx.save();
    ctx.translate(canvas.width, 0);
    ctx.scale(-1, 1);
    ctx.drawImage(imageSource, 0, 0, canvas.width, canvas.height);
    ctx.restore();
  }

  /** Start a new stroke at (x, y) */
  beginStroke(x, y) {
    this.isDrawing = true;
    this.lastPoint = { x, y };

    this.brush.applyToContext(this.drawCtx);
    this.drawCtx.beginPath();
    this.drawCtx.moveTo(x, y);
  }

  /** Add a point to the current stroke; draws a line segment */
  addPoint(x, y) {
    if (!this.isDrawing || !this.lastPoint) return;

    this.brush.applyToContext(this.drawCtx);
    this.drawCtx.beginPath();
    this.drawCtx.moveTo(this.lastPoint.x, this.lastPoint.y);
    this.drawCtx.lineTo(x, y);
    this.drawCtx.stroke();

    this.lastPoint = { x, y };
  }

  /** End the current stroke and save state to history */
  endStroke() {
    if (!this.isDrawing) return;
    this.isDrawing = false;
    this.lastPoint = null;
    this._saveSnapshot();
  }

  /** Clear the drawing canvas completely */
  clear() {
    this.drawCtx.clearRect(0, 0, this.drawCanvas.width, this.drawCanvas.height);
    this.history.clear();
    this._saveSnapshot();
  }

  /** Undo: restore previous snapshot */
  undo() {
    const snapshot = this.history.undo();
    if (snapshot) {
      this._restoreSnapshot(snapshot);
    }
  }

  /** Redo: restore undone snapshot */
  redo() {
    const snapshot = this.history.redo();
    if (snapshot) {
      this._restoreSnapshot(snapshot);
    }
  }

  /** Get canvas data URL for saving */
  getDataURL() {
    return this.drawCanvas.toDataURL('image/png');
  }

  /** Update fingertip cursor position */
  updateCursor(x, y, visible = true) {
    this.cursor.style.left = `${x}px`;
    this.cursor.style.top = `${y}px`;
    this.cursor.style.display = visible ? 'block' : 'none';
  }

  /** Update cursor size to match brush */
  updateCursorSize(px) {
    this.cursor.style.width = `${px}px`;
    this.cursor.style.height = `${px}px`;
  }

  /** Save current canvas state as a history snapshot */
  _saveSnapshot() {
    const imageData = this.drawCtx.getImageData(
      0, 0, this.drawCanvas.width, this.drawCanvas.height
    );
    this.history.push(imageData);
  }

  /** Restore canvas from a snapshot */
  _restoreSnapshot(imageData) {
    this.drawCtx.putImageData(imageData, 0, 0);
  }
}
