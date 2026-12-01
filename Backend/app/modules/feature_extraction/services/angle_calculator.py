import math
from typing import Any, Optional, Sequence
import numpy as np

from app.core.constants import DEFAULT_MIN_LANDMARK_VISIBILITY, PoseLandmarkIndex
from app.modules.feature_extraction.models.movement_features import (
    BodySide,
    JointAngleResult,
)


def calculate_2d_vector_angle(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    aspect_ratio: float = 1.0,
) -> float:
    """Calculates the geometric 2D angle (in degrees, [0.0, 180.0]) at vertex p2 between p1 and p3.

    Accounts for non-square camera sensor aspect ratios (width / height) by scaling
    the horizontal coordinate difference.

    Args:
        p1: Coordinates of first point (x, y).
        p2: Coordinates of middle vertex point (x, y).
        p3: Coordinates of third point (x, y).
        aspect_ratio: Image width / height ratio. Defaults to 1.0.

    Returns:
        Angle in degrees in the range [0.0, 180.0].

    Raises:
        ValueError: If any vector has near-zero length (coincident/identical points)
                    or coordinates contain NaN/Inf.
    """
    for pt in (p1, p2, p3):
        if not math.isfinite(pt[0]) or not math.isfinite(pt[1]):
            raise ValueError(f"Invalid non-finite coordinate in points: {p1}, {p2}, {p3}")

    if aspect_ratio <= 0.0 or not math.isfinite(aspect_ratio):
        raise ValueError(f"Aspect ratio must be strictly positive and finite. Got: {aspect_ratio}")

    # Compute vectors u = (p1 - p2) and v = (p3 - p2) adjusted for aspect ratio
    u_x = (p1[0] - p2[0]) * aspect_ratio
    u_y = p1[1] - p2[1]

    v_x = (p3[0] - p2[0]) * aspect_ratio
    v_y = p3[1] - p2[1]

    norm_u = math.sqrt(u_x * u_x + u_y * u_y)
    norm_v = math.sqrt(v_x * v_x + v_y * v_y)

    # Check for zero-length vectors
    if norm_u < 1e-7 or norm_v < 1e-7:
        raise ValueError(
            "Zero-length vector detected: landmarks are coincident or identical. "
            f"Norm u: {norm_u:.2e}, Norm v: {norm_v:.2e}"
        )

    # Dot product
    dot_product = u_x * v_x + u_y * v_y

    # Cosine clamped to [-1.0, 1.0] to prevent floating point domain errors
    cosine_theta = max(-1.0, min(1.0, dot_product / (norm_u * norm_v)))

    # Compute angle in degrees
    angle_rad = math.acos(cosine_theta)
    angle_deg = math.degrees(angle_rad)

    return round(angle_deg, 2)


def _get_landmark_coords_and_vis(
    landmarks: Sequence[Any],
    index: int,
) -> tuple[tuple[float, float], float]:
    """Helper to safely extract (x, y) and visibility from landmark objects or dicts."""
    if index < 0 or index >= len(landmarks):
        raise ValueError(f"Missing required landmark index {index}. Total landmarks available: {len(landmarks)}")

    lm = landmarks[index]

    if isinstance(lm, dict):
        x = float(lm.get("x", 0.0))
        y = float(lm.get("y", 0.0))
        vis = float(lm.get("visibility", 1.0))
    else:
        x = float(getattr(lm, "x", 0.0))
        y = float(getattr(lm, "y", 0.0))
        vis = float(getattr(lm, "visibility", 1.0))

    return (x, y), vis


def calculate_elbow_angle(
    landmarks: Sequence[Any],
    side: BodySide = BodySide.RIGHT,
    aspect_ratio: float = 1.0,
    min_visibility_threshold: float = DEFAULT_MIN_LANDMARK_VISIBILITY,
) -> JointAngleResult:
    """Calculates elbow internal angle and clinical flexion angle.

    Biomechanical definition:
      - Internal angle (θ_internal): Angle between upper arm (elbow->shoulder) and forearm (elbow->wrist).
        Fully extended arm ≈ 180°, curled/flexed arm ≈ 30°-50°.
      - Clinical flexion angle (θ_flexion): Measured from anatomical neutral (0° at full extension):
        θ_flexion = 180.0° - θ_internal. (e.g. 180° - 40° = 140° flexion).

    Landmarks:
      - Left: Shoulder (11), Elbow (13, vertex), Wrist (15)
      - Right: Shoulder (12), Elbow (14, vertex), Wrist (16)
    """
    if side == BodySide.LEFT:
        shoulder_idx = PoseLandmarkIndex.LEFT_SHOULDER
        elbow_idx = PoseLandmarkIndex.LEFT_ELBOW
        wrist_idx = PoseLandmarkIndex.LEFT_WRIST
    else:
        shoulder_idx = PoseLandmarkIndex.RIGHT_SHOULDER
        elbow_idx = PoseLandmarkIndex.RIGHT_ELBOW
        wrist_idx = PoseLandmarkIndex.RIGHT_WRIST

    shoulder_pt, vis_shoulder = _get_landmark_coords_and_vis(landmarks, shoulder_idx)
    elbow_pt, vis_elbow = _get_landmark_coords_and_vis(landmarks, elbow_idx)
    wrist_pt, vis_wrist = _get_landmark_coords_and_vis(landmarks, wrist_idx)

    internal_angle = calculate_2d_vector_angle(shoulder_pt, elbow_pt, wrist_pt, aspect_ratio=aspect_ratio)
    flexion_angle = round(max(0.0, 180.0 - internal_angle), 2)

    min_vis = min(vis_shoulder, vis_elbow, vis_wrist)
    is_reliable = min_vis >= min_visibility_threshold

    warning_msg = None
    if not is_reliable:
        side_tr = "Sol" if side == BodySide.LEFT else "Sağ"
        warning_msg = (
            f"Düşük görünürlük uyarısı ({min_vis:.2f} < {min_visibility_threshold:.2f}): "
            f"{side_tr} dirsek fleksiyonu ölçümü güvenilir olmayabilir."
        )

    return JointAngleResult(
        joint_name="elbow",
        side=side,
        internal_angle=internal_angle,
        flexion_angle=flexion_angle,
        is_reliable=is_reliable,
        min_visibility=round(min_vis, 4),
        warning_message=warning_msg,
    )


def calculate_shoulder_angle(
    landmarks: Sequence[Any],
    side: BodySide = BodySide.RIGHT,
    aspect_ratio: float = 1.0,
    min_visibility_threshold: float = DEFAULT_MIN_LANDMARK_VISIBILITY,
) -> JointAngleResult:
    """Calculates shoulder internal angle and clinical flexion angle.

    Biomechanical definition:
      - Clinical flexion angle (θ_flexion): Angle between trunk axis (shoulder->hip)
        and upper arm (shoulder->elbow).
      - In anatomical neutral, arm rests beside hip (θ_flexion ≈ 0°).
      - As arm is raised forward and upward overhead, angle increases from 0° up to ≈ 180°.

    Landmarks:
      - Left: Hip (23), Shoulder (11, vertex), Elbow (13)
      - Right: Hip (24), Shoulder (12, vertex), Elbow (14)
    """
    if side == BodySide.LEFT:
        hip_idx = PoseLandmarkIndex.LEFT_HIP
        shoulder_idx = PoseLandmarkIndex.LEFT_SHOULDER
        elbow_idx = PoseLandmarkIndex.LEFT_ELBOW
    else:
        hip_idx = PoseLandmarkIndex.RIGHT_HIP
        shoulder_idx = PoseLandmarkIndex.RIGHT_SHOULDER
        elbow_idx = PoseLandmarkIndex.RIGHT_ELBOW

    hip_pt, vis_hip = _get_landmark_coords_and_vis(landmarks, hip_idx)
    shoulder_pt, vis_shoulder = _get_landmark_coords_and_vis(landmarks, shoulder_idx)
    elbow_pt, vis_elbow = _get_landmark_coords_and_vis(landmarks, elbow_idx)

    # Angle at shoulder vertex between hip (downward trunk line) and elbow (arm line)
    flexion_angle = calculate_2d_vector_angle(hip_pt, shoulder_pt, elbow_pt, aspect_ratio=aspect_ratio)
    internal_angle = flexion_angle

    min_vis = min(vis_hip, vis_shoulder, vis_elbow)
    is_reliable = min_vis >= min_visibility_threshold

    warning_msg = None
    if not is_reliable:
        side_tr = "Sol" if side == BodySide.LEFT else "Sağ"
        warning_msg = (
            f"Düşük görünürlük uyarısı ({min_vis:.2f} < {min_visibility_threshold:.2f}): "
            f"{side_tr} omuz fleksiyonu ölçümü güvenilir olmayabilir."
        )

    return JointAngleResult(
        joint_name="shoulder",
        side=side,
        internal_angle=internal_angle,
        flexion_angle=flexion_angle,
        is_reliable=is_reliable,
        min_visibility=round(min_vis, 4),
        warning_message=warning_msg,
    )


def calculate_trunk_tilt(
    landmarks: Sequence[Any],
    aspect_ratio: float = 1.0,
    min_visibility_threshold: float = DEFAULT_MIN_LANDMARK_VISIBILITY,
    tilt_threshold_deg: float = 10.0,
) -> tuple[float, bool, bool, Optional[str]]:
    """Calculates lateral trunk tilt angle (in degrees) relative to the true vertical axis.

    Returns:
        (tilt_angle_deg, is_compensating, is_reliable, warning_message)
    """
    left_shoulder, vis_ls = _get_landmark_coords_and_vis(landmarks, PoseLandmarkIndex.LEFT_SHOULDER)
    right_shoulder, vis_rs = _get_landmark_coords_and_vis(landmarks, PoseLandmarkIndex.RIGHT_SHOULDER)
    left_hip, vis_lh = _get_landmark_coords_and_vis(landmarks, PoseLandmarkIndex.LEFT_HIP)
    right_hip, vis_rh = _get_landmark_coords_and_vis(landmarks, PoseLandmarkIndex.RIGHT_HIP)

    min_vis = min(vis_ls, vis_rs, vis_lh, vis_rh)
    is_reliable = min_vis >= min_visibility_threshold

    # Midpoints
    mid_shoulder = ((left_shoulder[0] + right_shoulder[0]) / 2.0, (left_shoulder[1] + right_shoulder[1]) / 2.0)
    mid_hip = ((left_hip[0] + right_hip[0]) / 2.0, (left_hip[1] + right_hip[1]) / 2.0)

    # Spine vector pointing from mid_hip to mid_shoulder (upwards in body space, Δy < 0 in image space)
    s_x = (mid_shoulder[0] - mid_hip[0]) * aspect_ratio
    s_y = mid_shoulder[1] - mid_hip[1]

    norm_s = math.sqrt(s_x * s_x + s_y * s_y)
    if norm_s < 1e-7:
        raise ValueError("Zero-length spine vector: mid-shoulder and mid-hip are coincident.")

    # Angle with true vertical upward vector (0.0, -1.0)
    # dot((s_x, s_y), (0, -1)) = -s_y
    cos_tilt = max(-1.0, min(1.0, -s_y / norm_s))
    tilt_deg = round(math.degrees(math.acos(cos_tilt)), 2)

    is_compensating = tilt_deg > tilt_threshold_deg

    warning_msg = None
    if not is_reliable:
        warning_msg = f"Gövde eğilmesi ölçümünde düşük görünürlük ({min_vis:.2f} < {min_visibility_threshold:.2f})."

    return tilt_deg, is_compensating, is_reliable, warning_msg


def calculate_shoulder_elevation(
    landmarks: Sequence[Any],
    aspect_ratio: float = 1.0,
    min_visibility_threshold: float = DEFAULT_MIN_LANDMARK_VISIBILITY,
    elevation_threshold_deg: float = 10.0,
) -> tuple[float, bool, bool, Optional[str]]:
    """Calculates shoulder line elevation/asymmetry angle (in degrees) relative to the horizontal axis.

    Returns:
        (elevation_angle_deg, is_elevating, is_reliable, warning_message)
    """
    left_shoulder, vis_ls = _get_landmark_coords_and_vis(landmarks, PoseLandmarkIndex.LEFT_SHOULDER)
    right_shoulder, vis_rs = _get_landmark_coords_and_vis(landmarks, PoseLandmarkIndex.RIGHT_SHOULDER)

    min_vis = min(vis_ls, vis_rs)
    is_reliable = min_vis >= min_visibility_threshold

    # Vector from left to right shoulder
    w_x = (right_shoulder[0] - left_shoulder[0]) * aspect_ratio
    w_y = right_shoulder[1] - left_shoulder[1]

    norm_w = math.sqrt(w_x * w_x + w_y * w_y)
    if norm_w < 1e-7:
        raise ValueError("Zero-length shoulder vector: left and right shoulders are coincident.")

    # Angle deviation from horizontal axis: |sin(theta)| = |w_y| / norm_w
    sin_elev = max(0.0, min(1.0, abs(w_y) / norm_w))
    elev_deg = round(math.degrees(math.asin(sin_elev)), 2)

    is_elevating = elev_deg > elevation_threshold_deg

    warning_msg = None
    if not is_reliable:
        warning_msg = f"Omuz yükselmesi ölçümünde düşük görünürlük ({min_vis:.2f} < {min_visibility_threshold:.2f})."

    return elev_deg, is_elevating, is_reliable, warning_msg
