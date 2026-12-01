from pydantic import BaseModel


class Landmark2D(BaseModel):
    """Normalized pose landmark matching MediaPipe Pose output (with optional z)."""

    index: int
    x: float
    y: float
    z: float = 0.0
    visibility: float = 1.0


class PoseEstimationResult(BaseModel):
    """Extracted landmarks and visibility guard status."""

    pose_detected: bool = True
    landmarks: list[Landmark2D]
    visibility_ok: bool
    warning_message: str | None = None
    missing_landmarks: list[int] = []
