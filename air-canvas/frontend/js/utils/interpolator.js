/**
 * Air Canvas — Point Interpolator
 *
 * Catmull-Rom spline interpolation between received server points.
 * The server sends ~30 points/sec; this generates intermediate points
 * so the canvas renders smooth curves at 60fps.
 *
 * Usage:
 *   const interp = new Interpolator();
 *   interp.addPoint(x, y);
 *   const points = interp.getInterpolatedPoints();  // returns array
 */
class Interpolator {
  constructor() {
    this.history = [];   // { x, y } — last N received points
    this.maxHistory = 4; // Need at least 4 for Catmull-Rom
  }

  /** Add a newly received point from the server */
  addPoint(x, y) {
    this.history.push({ x, y });
    if (this.history.length > this.maxHistory) {
      this.history.shift();
    }
  }

  /** Clear history (call when a new stroke starts) */
  reset() {
    this.history = [];
  }

  /**
   * Generate interpolated points between the last two received points
   * using Catmull-Rom spline.
   *
   * Returns an array of {x, y} points to render (includes the new point).
   */
  getInterpolatedPoints() {
    const n = this.history.length;
    if (n < 2) return this.history.slice();

    // We interpolate between the last two points
    const p1 = this.history[n - 2];  // previous
    const p2 = this.history[n - 1];  // current

    // Control points for Catmull-Rom (need 4 total)
    const p0 = n >= 3 ? this.history[n - 3] : p1;
    const p3 = n >= 4 ? this.history[n - 4] : p2;

    // Number of interpolation steps (60fps display / ~30fps data ≈ 2)
    const steps = 2;
    const result = [];

    // Catmull-Rom tension parameter (0 = standard, 0.5 = centripetal)
    const tension = 0.5;

    for (let i = 0; i < steps; i++) {
      const t = (i + 1) / steps;
      const tt = t * t;
      const ttt = tt * t;

      // Catmull-Rom basis matrix
      const c1 = -tension * ttt + 2 * tension * tt - tension * t;
      const c2 = (2 - tension) * ttt + (tension - 3) * tt + 1;
      const c3 = (tension - 2) * ttt + (3 - 2 * tension) * tt + tension * t;
      const c4 = tension * ttt - tension * tt;

      const ix = c1 * p0.x + c2 * p1.x + c3 * p2.x + c4 * p3.x;
      const iy = c1 * p0.y + c2 * p1.y + c3 * p2.y + c4 * p3.y;

      result.push({ x: ix, y: iy });
    }

    return result;
  }
}
