"""
Feature Extractor for Shape Recognition

Extracts geometric features from stroke / contour data to classify
drawn shapes using rule-based heuristics.

The pipeline:
  1. Extract stroke contours from a canvas image
  2. Simplify contours using Ramer-Douglas-Peucker
  3. Compute features: vertex count, circularity, convexity, aspect ratio
  4. Classify based on feature thresholds
"""
import math
from typing import List, Tuple


def extract_contours(pil_image) -> List[List[Tuple[int, int]]]:
    """
    Extract connected-component contours from a PIL image.

    Returns a list of contours, each as a list of (x, y) pixel
    coordinates. Filters out noise (contours < 50 pixels).
    """
    # Convert PIL → OpenCV format
    import cv2
    import numpy as np

    img = np.array(pil_image.convert("L"))
    # Threshold to binary (anything non-black is foreground)
    _, binary = cv2.threshold(img, 10, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    result = []
    for cnt in contours:
        if cv2.contourArea(cnt) > 50:
            # Flatten to (x, y) list
            points = [(int(pt[0][0]), int(pt[0][1])) for pt in cnt]
            result.append(points)
    return result


def simplify_polygon(points: List[Tuple[int, int]],
                     epsilon: float = 2.0) -> List[Tuple[int, int]]:
    """
    Ramer-Douglas-Peucker simplification.

    Reduces the number of points while preserving the shape.
    epsilon = max distance from original polyline (in pixels).
    """
    if len(points) <= 3:
        return points

    import cv2
    import numpy as np
    pts = np.array(points, dtype=np.int32)
    simplified = cv2.approxPolyDP(pts, epsilon, closed=True)
    return [(int(p[0][0]), int(p[0][1])) for p in simplified]


def contour_area(points: List[Tuple[int, int]]) -> float:
    """Polygon area using the Shoelace formula."""
    n = len(points)
    if n < 3:
        return 0.0
    area = 0.0
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return abs(area) / 2.0


def contour_perimeter(points: List[Tuple[int, int]]) -> float:
    """Total perimeter of the polygon."""
    n = len(points)
    if n < 2:
        return 0.0
    perim = 0.0
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        perim += math.hypot(x2 - x1, y2 - y1)
    return perim


def circularity(points: List[Tuple[int, int]]) -> float:
    """
    How close the shape is to a perfect circle.

    1.0 = perfect circle, 0.0 = degenerate.
    Formula: 4π × area / perimeter²
    """
    area = contour_area(points)
    perim = contour_perimeter(points)
    if perim == 0:
        return 0.0
    return (4.0 * math.pi * area) / (perim * perim)


def convexity(points: List[Tuple[int, int]]) -> float:
    """
    Ratio of contour area to convex hull area.

    1.0 = fully convex (no indentations).
    """
    import cv2
    import numpy as np

    pts = np.array(points, dtype=np.int32)
    area_contour = cv2.contourArea(pts)
    hull = cv2.convexHull(pts)
    area_hull = cv2.contourArea(hull)
    if area_hull == 0:
        return 1.0
    return area_contour / area_hull


def aspect_ratio(points: List[Tuple[int, int]]) -> float:
    """Width / height of the bounding rectangle."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    w = max(xs) - min(xs)
    h = max(ys) - min(ys)
    if h == 0:
        return 1.0
    return w / h


def classify_shape(points: List[Tuple[int, int]]) -> dict:
    """
    Classify a simplified contour as a recognised shape.

    Returns {"shape": str, "confidence": float}.
    """
    n_vertices = len(points)
    circ = circularity(points)
    conv = convexity(points)
    ar = aspect_ratio(points)

    # Heuristic rules
    if n_vertices < 3:
        return {"shape": "line", "confidence": 0.7}

    # Circle / ellipse (high circularity, many vertices after simplification)
    if circ > 0.8 and n_vertices >= 6:
        if 0.8 <= ar <= 1.2:
            return {"shape": "circle", "confidence": min(circ, 0.95)}
        return {"shape": "ellipse", "confidence": min(circ, 0.85)}

    # Triangle (3 vertices, moderate circularity)
    if n_vertices <= 4 and conv > 0.9:
        return {"shape": "triangle", "confidence": 0.8}

    # Rectangle / square (4 vertices, high convexity)
    if n_vertices <= 5 and conv > 0.9:
        if 0.8 <= ar <= 1.2:
            return {"shape": "square", "confidence": 0.85}
        return {"shape": "rectangle", "confidence": 0.8}

    # Diamond (4 vertices, rotated)
    if n_vertices <= 5:
        return {"shape": "diamond", "confidence": 0.6}

    # Pentagon, hexagon
    if n_vertices <= 7:
        return {"shape": "pentagon", "confidence": 0.5}

    # Default: unrecognised closed shape
    return {"shape": "polygon", "confidence": 0.4}
