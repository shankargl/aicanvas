/**
 * Air Canvas — Brush Configuration
 *
 * Defines brush presets and manages the current brush state.
 */
class BrushManager {
  constructor() {
    this.reset();
  }

  /** Set brush back to defaults */
  reset() {
    this.tool = 'pen';         // 'pen' | 'eraser'
    this.color = '#FFFFFF';
    this.size = 4;
    this.opacity = 1.0;
    this.cap = 'round';
    this.join = 'round';
  }

  /** Apply a brush preset */
  setTool(tool) {
    this.tool = tool;
    if (tool === 'eraser') {
      this.color = '#000000';
      this.size = 20;
      this.opacity = 1.0;
    } else {
      this.color = '#FFFFFF';
      this.size = 4;
      this.opacity = 1.0;
    }
  }

  /** Update individual brush properties */
  setColor(hex) {
    this.color = hex;
    if (this.tool === 'eraser') this.tool = 'pen';
  }

  setSize(px) {
    this.size = clamp(px, 2, 50);
  }

  setOpacity(val) {
    this.opacity = clamp(val, 0.1, 1.0);
  }

  /** Get the current brush config as a plain object */
  getConfig() {
    return {
      tool: this.tool,
      color: this.color,
      size: this.size,
      opacity: this.opacity,
      cap: this.cap,
      join: this.join,
    };
  }

  /** Apply brush config to a Canvas 2D context */
  applyToContext(ctx) {
    ctx.strokeStyle = this.color;
    ctx.lineWidth = this.size;
    ctx.globalAlpha = this.opacity;
    ctx.lineCap = this.cap;
    ctx.lineJoin = this.join;

    if (this.tool === 'eraser') {
      ctx.globalCompositeOperation = 'destination-out';
    } else {
      ctx.globalCompositeOperation = 'source-over';
    }
  }
}
