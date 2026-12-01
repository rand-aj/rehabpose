from pydantic import BaseModel

from app.modules.feature_extraction.models.movement_features import CompletedRepetition


class SessionResult(BaseModel):
    """Post-session summary based on feature extraction data."""

    session_id: str
    exercise_id: str
    total_repetitions: int
    average_rom_deg: float
    average_duration_s: float
    visibility_warnings_count: int
    repetitions: list[CompletedRepetition]
