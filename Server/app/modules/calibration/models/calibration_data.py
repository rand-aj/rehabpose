from pydantic import BaseModel


class BaselineCalibration(BaseModel):
    """Ephemeral initial calibration reference for a single live session."""

    session_id: str
    exercise_id: str
    side: str
    calibrated: bool = True
    posture_reliable: bool = True
    baseline_joint_angle_deg: float
    baseline_secondary_angle_deg: float | None = None
    baseline_trunk_lean_sideways_deg: float
    baseline_trunk_lean_depth_deg: float
    baseline_shoulder_elevation_ratio: float
    frames_used: int
