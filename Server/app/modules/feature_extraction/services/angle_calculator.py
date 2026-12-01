import math
from typing import Protocol


class Point2D(Protocol):
    x: float
    y: float


class Point3D(Protocol):
    x: float
    y: float
    z: float


def calculate_angle_3_points(
    a: Point2D, b: Point2D, c: Point2D, aspect_ratio: float = 1.0
) -> float:
    """Compute angle (in degrees, [0, 180]) at vertex b using theta = arccos((u . v)/(|u||v|))."""
    ux = (a.x - b.x) * aspect_ratio
    uy = a.y - b.y
    vx = (c.x - b.x) * aspect_ratio
    vy = c.y - b.y

    mag_u = math.hypot(ux, uy)
    mag_v = math.hypot(vx, vy)
    if mag_u == 0.0 or mag_v == 0.0:
        return 0.0

    cos_theta = (ux * vx + uy * vy) / (mag_u * mag_v)
    cos_theta = max(-1.0, min(1.0, cos_theta))
    return math.degrees(math.acos(cos_theta))


def calculate_elbow_angle(
    shoulder: Point2D, elbow: Point2D, wrist: Point2D, aspect_ratio: float = 1.0
) -> float:
    """Compute Elbow Flexion angle at the elbow joint (Shoulder - Elbow - Wrist)."""
    return calculate_angle_3_points(shoulder, elbow, wrist, aspect_ratio=aspect_ratio)


def calculate_shoulder_angle(
    hip: Point2D, shoulder: Point2D, elbow: Point2D, aspect_ratio: float = 1.0
) -> float:
    """Compute Shoulder Flexion angle at the shoulder joint (Hip - Shoulder - Elbow)."""
    return calculate_angle_3_points(hip, shoulder, elbow, aspect_ratio=aspect_ratio)


def calculate_angle_difference_deg(current_deg: float, reference_deg: float) -> float:
    """Signed shortest angular difference (current - reference) in [-180, 180] degrees."""
    return ((current_deg - reference_deg + 180.0) % 360.0) - 180.0


def calculate_trunk_lean_sideways_deg(
    shoulder: Point2D,
    opposite_shoulder: Point2D,
    hip: Point2D,
    opposite_hip: Point2D,
    aspect_ratio: float = 1.0,
) -> float:
    """Compute signed lateral trunk lean (degrees) using atan2(x_s - x_h, y_h - y_s)."""
    mid_sx = (shoulder.x + opposite_shoulder.x) / 2.0
    mid_sy = (shoulder.y + opposite_shoulder.y) / 2.0
    mid_hx = (hip.x + opposite_hip.x) / 2.0
    mid_hy = (hip.y + opposite_hip.y) / 2.0

    dx = (mid_sx - mid_hx) * aspect_ratio
    dy = mid_hy - mid_sy  # positive when upright in image coordinates (y_h > y_s)
    if math.hypot(dx, dy) == 0.0:
        return 0.0
    return math.degrees(math.atan2(dx, dy))


def calculate_trunk_lean_depth_deg(shoulder: Point3D, hip: Point3D) -> float:
    """Estimate forward/backward trunk lean (degrees) using MediaPipe relative depth z."""
    dz = shoulder.z - hip.z
    dy = shoulder.y - hip.y
    if math.hypot(dz, dy) == 0.0:
        return 0.0
    return math.degrees(math.atan2(dz, -dy))


def calculate_shoulder_elevation_ratio(
    active_shoulder: Point2D, opposite_shoulder: Point2D, hip: Point2D
) -> float:
    """Normalized vertical shoulder position relative to opposite shoulder and trunk length."""
    trunk_len = math.hypot(active_shoulder.x - hip.x, active_shoulder.y - hip.y)
    if trunk_len == 0.0:
        return 0.0
    # Positive when active shoulder is higher (smaller y in image coordinates)
    return (opposite_shoulder.y - active_shoulder.y) / trunk_len
