/**
 * Air Canvas — Status Bar Controller
 *
 * Updates connection indicator, FPS counter, mode, and hand status.
 */
class StatusController {
  constructor() {
    this.connIndicator = document.getElementById('conn-indicator');
    this.connText = document.getElementById('conn-text');
    this.fpsDisplay = document.getElementById('fps-display');
    this.modeDisplay = document.getElementById('mode-display');
    this.handStatus = document.getElementById('hand-status');

    this.fps = 0;
    this.frameCount = 0;
    this.lastFpsUpdate = performance.now();
  }

  /** Update connection state */
  setConnected(state) {
    this.connIndicator.className = 'status-indicator ' + (state ? 'connected' : 'disconnected');
    this.connText.textContent = state ? 'Connected' : 'Disconnected';
  }

  /** Track FPS — call every frame */
  tick() {
    this.frameCount++;
    const now = performance.now();
    if (now - this.lastFpsUpdate >= 1000) {
      this.fps = this.frameCount;
      this.frameCount = 0;
      this.lastFpsUpdate = now;

      // Update display and colour-code
      this.fpsDisplay.textContent = this.fps;
      this.fpsDisplay.className = this.fps < 15 ? 'low' : this.fps < 25 ? 'ok' : 'good';
    }
  }

  /** Update the mode indicator */
  setMode(mode) {
    this.modeDisplay.textContent = mode.charAt(0).toUpperCase() + mode.slice(1);
    this.modeDisplay.className = mode;
  }

  /** Update hand detection status */
  setHandDetected(detected) {
    this.handStatus.textContent = detected ? 'Yes' : 'No';
  }
}
