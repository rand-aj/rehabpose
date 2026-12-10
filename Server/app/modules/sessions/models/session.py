from typing import Literal
from pydantic import BaseModel


class CreateSessionRequest(BaseModel):
    """Request to open an ephemeral exercise session."""

    exercise_id: str
    calibration_mode: Literal["fixed", "personalized"] = "fixed"
    personalized_target_rom_deg: float | None = None
    physiotherapist_approved: bool = False


class SessionStatus(BaseModel):
    """Public state of a live session."""

    session_id: str
    exercise_id: str
    detected_side: str = "unknown"   # filled in after first valid frame
    status: str = "active"           # "calibrating" | "active" | "completed"
    calibration_mode: Literal["fixed", "personalized"] = "fixed"
    target_rom_deg: float = 105.0
    physiotherapist_approved: bool = False
    calibrated: bool = False
    calibration_frames_collected: int = 0
    calibration_frames_required: int = 8
    repetition_count: int = 0
    total_frames: int = 0
    visibility_warnings: int = 0
