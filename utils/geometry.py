"""
Core computational geometry used by the Smart Footfall Counter & Restricted
Zone Monitor.

Implements the two mathematical models described in the project synopsis:
  - Section 6.2: Bidirectional Tripwire Vector Crossings (cross product)
  - Section 6.3: Point-in-Polygon Geofence Intrusion (Ray-Casting Algorithm)
"""

from typing import List, Tuple

Point = Tuple[float, float]


def cross_product_side(px: float, py: float, x1: float, y1: float,
                        x2: float, y2: float) -> float:
    """
    Returns the signed cross product V of point P against the tripwire line
    segment A(x1, y1) -> B(x2, y2):

        V = (x_p - x1) * (y2 - y1) - (y_p - y1) * (x2 - x1)

    V > 0  -> point lies on one side of the line
    V < 0  -> point lies on the other side
    V == 0 -> point lies exactly on the line

    A sign change of V for the same tracked subject between consecutive
    frames indicates a completed line-crossing event.
    """
    return (px - x1) * (y2 - y1) - (py - y1) * (x2 - x1)


def crossing_direction(prev_side: float, curr_side: float) -> str:
    """
    Given the previous and current signed side values for a tracked subject,
    determine whether a crossing occurred and in which direction.

    Returns one of: "IN", "OUT", or "" (no crossing).

    Convention used here (can be flipped depending on camera orientation):
      negative -> positive  => "IN"
      positive -> negative  => "OUT"
    """
    if prev_side == 0 or curr_side == 0:
        return ""  # sitting exactly on the line, ambiguous - ignore
    if prev_side < 0 and curr_side > 0:
        return "IN"
    if prev_side > 0 and curr_side < 0:
        return "OUT"
    return ""


def point_in_polygon_ray_casting(point: Point, polygon: List[Point]) -> bool:
    """
    Ray-Casting Algorithm (Section 6.3).

    Casts a ray from `point` in the +x horizontal direction toward infinity
    and counts how many edges of `polygon` it intersects. An odd number of
    intersections means the point is inside the polygon.

    polygon: list of (x, y) vertices, in order (does not need to be closed
             explicitly - the last vertex connects back to the first).
    """
    x, y = point
    n = len(polygon)
    inside = False

    if n < 3:
        return False

    x1, y1 = polygon[0]
    for i in range(1, n + 1):
        x2, y2 = polygon[i % n]

        # Check if the horizontal ray at height y could cross this edge
        if y > min(y1, y2):
            if y <= max(y1, y2):
                if x <= max(x1, x2):
                    if y1 != y2:
                        x_intersect = (y - y1) * (x2 - x1) / (y2 - y1) + x1
                    else:
                        x_intersect = x1
                    if x1 == x2 or x <= x_intersect:
                        inside = not inside
        x1, y1 = x2, y2

    return inside


def bottom_center_anchor(box: Tuple[float, float, float, float]) -> Point:
    """
    Given a bounding box [x1, y1, x2, y2], returns the bottom-center anchor
    point used for tripwire crossing and geofence checks (this represents
    roughly where a person's feet are, which is more stable for spatial
    analytics than the box centroid).
    """
    x1, y1, x2, y2 = box
    return ((x1 + x2) / 2.0, y2)
