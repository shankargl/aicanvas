"""
Real-time Smoothing Filters

OneEuroFilter — adaptive low-pass filter that reduces jitter while
preserving responsiveness during fast movement. This is the
state-of-the-art for real-time hand tracking smoothing.

ExponentialMovingAverage — simple fallback / additional smoothing layer.
"""
import math
import time


class OneEuroFilter:
    """
    Adaptive low-pass filter with velocity-based cutoff adjustment.

    Reference: "1€ Filter" by Géry Casiez et al.
    https://cristal.univ-lille.fr/~casiez/1euro/

    When the hand moves slowly → lower cutoff → more smoothing (less jitter).
    When the hand moves fast → higher cutoff → less lag.

    Args:
        min_cutoff: Minimum cutoff frequency (Hz). Lower = smoother but laggier.
        beta: Velocity sensitivity. Higher = less lag during fast movement.
        d_cutoff: Cutoff for derivative estimation (Hz).
    """

    def __init__(self, min_cutoff: float = 1.0, beta: float = 0.007,
                 d_cutoff: float = 1.0):
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff
        self._x_prev: float | None = None
        self._dx_prev: float = 0.0
        self._last_time: float | None = None

    def __call__(self, x: float, timestamp: float | None = None) -> float:
        """Apply filter to a new sample. Returns smoothed value."""
        if timestamp is None:
            timestamp = time.time()

        # First sample → pass through
        if self._last_time is None:
            self._x_prev = x
            self._dx_prev = 0.0
            self._last_time = timestamp
            return x

        dt = timestamp - self._last_time
        if dt <= 0.0:
            return self._x_prev

        # 1. Estimate derivative (raw velocity)
        dx = (x - self._x_prev) / dt

        # 2. Smooth the derivative with a fixed low-pass
        alpha_d = self._alpha(dt, self.d_cutoff)
        dx_hat = alpha_d * dx + (1.0 - alpha_d) * self._dx_prev

        # 3. Adaptive cutoff: higher velocity → higher cutoff → less smoothing
        cutoff = self.min_cutoff + self.beta * abs(dx_hat)

        # 4. Smooth the signal with the adaptive cutoff
        alpha = self._alpha(dt, cutoff)
        x_hat = alpha * x + (1.0 - alpha) * self._x_prev

        # 5. Store state
        self._x_prev = x_hat
        self._dx_prev = dx_hat
        self._last_time = timestamp

        return x_hat

    def reset(self) -> None:
        """Clear filter state (call when hand is lost/reacquired)."""
        self._x_prev = None
        self._dx_prev = 0.0
        self._last_time = None

    @staticmethod
    def _alpha(dt: float, cutoff: float) -> float:
        """Compute the smoothing factor for a given time delta and cutoff."""
        if cutoff <= 0.0 or dt <= 0.0:
            return 1.0
        tau = 1.0 / (2.0 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)


class ExponentialMovingAverage:
    """
    Simple EMA smoothing.

    alpha = 0.0 → no smoothing (pass-through)
    alpha = 1.0 → infinite smoothing (constant)
    Typical value: 0.3 – 0.5 for slight smoothing.
    """

    def __init__(self, alpha: float = 0.4):
        self.alpha = alpha
        self._value: float | None = None

    def __call__(self, x: float) -> float:
        if self._value is None:
            self._value = x
        else:
            self._value = self.alpha * x + (1.0 - self.alpha) * self._value
        return self._value

    def reset(self) -> None:
        self._value = None
