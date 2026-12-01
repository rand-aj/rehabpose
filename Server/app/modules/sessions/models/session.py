from pydantic import BaseModel
from app.modules.feature_extraction.models.movement_features import FeatureExtractionResult


class CreateSessionRequest(BaseModel):
    """Request to open an ephemeral exercise session."""

    exercise_id: str
    # side is auto-detected from landmark visibility — not required from client


class SessionStatus(BaseModel):
    """Public state of a live session."""

    session_id: str
    exercise_id: str
    detected_side: str = "unknown"   # filled in after first valid frame
    status: str = "active"           # "calibrating" | "active" | "completed"
    calibrated: bool = False
    calibration_frames_collected: int = 0
    calibration_frames_required: int = 8
    repetition_count: int = 0
    visibility_warnings: int = 0
