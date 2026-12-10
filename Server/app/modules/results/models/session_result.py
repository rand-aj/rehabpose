from typing import Literal
from pydantic import BaseModel

from app.modules.feature_extraction.models.movement_features import CompletedRepetition


class SessionResult(BaseModel):
    """Post-session summary based on feature extraction data."""

    session_id: str
    exercise_id: str
    calibration_mode: Literal["fixed", "personalized"] = "fixed"
    target_rom_deg: float = 105.0
    physiotherapist_approved: bool = False
    total_repetitions: int
    average_rom_deg: float
    average_duration_s: float
    total_frames: int = 0
    visibility_warnings_count: int
    low_visibility_rejection_rate_pct: float = 0.0
    repetitions: list[CompletedRepetition]
