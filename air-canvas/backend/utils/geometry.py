"""
Coordinate Geometry Utilities

Functions for coordinate transformation, distance calculation,
angle measurement, and spatial reasoning used by the tracker
and gesture recogniser.
"""
import math


def distance(x1: float, y1: float, x2: float, y2: float) -> float:
    """Euclidean distance between two 2D points."""
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def angle_between(p1: tuple, p2: tuple, p3: tuple) -> float:
    """
    Angle (in radians) at p2 formed by vectors p1→p2 and p2→p3.

    Returns value in [0, π].
    0° = collinear, 180° = fully extended.
    """
    v1 = (p1[0] - p2[0], p1[1] - p2[1])
    v2 = (p3[0] - p2[0], p3[1] - p2[1])
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    mag1 = math.hypot(v1[0], v1[1])
    mag2 = math.hypot(v2[0], v2[1])
    if mag1 * mag2 == 0:
        return 0.0
    cos_a = max(-1.0, min(1.0, dot / (mag1 * mag2)))
    return math.acos(cos_a)


def normalize_angle(rad: float) -> float:
    """Normalise angle to [0, 2π)."""
    return rad % (2.0 * math.pi)


def mirror_x(x: float) -> float:
    """Mirror normalised X coordinate: 0→1, 1→0."""
    return 1.0 - x


def clamp(value: float, low: float, high: float) -> float:
    """Constrain value to [low, high]."""
    return max(low, min(high, value))
