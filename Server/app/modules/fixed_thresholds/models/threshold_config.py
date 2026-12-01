from pydantic import BaseModel


class ThresholdConfig(BaseModel):
    """Standardized biomechanical thresholds for an exercise (flexion angle in degrees)."""

    exercise_id: str
    start_angle_max: float
    target_peak_angle: float
    min_rom: float
    incomplete_peak_ratio: float = 0.5
    min_duration_s: float = 0.6
    max_duration_s: float = 12.0
    stall_timeout_s: float = 4.0
    max_trunk_lean_deg: float = 15.0
    max_shoulder_elevation_ratio: float = 0.12
    max_elbow_flexion_deg: float | None = None
