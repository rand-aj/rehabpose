from enum import Enum
from pydantic import BaseModel


class RepetitionPhase(str, Enum):
    """5-state Repetition Count State Machine."""

    START_POSITION = "START_POSITION"
    MOVING = "MOVING"
    TARGET_POSITION = "TARGET_POSITION"
    RETURNING = "RETURNING"
    COMPLETED = "COMPLETED"


class CompensatoryMovementStatus(BaseModel):
    """Compensatory movement detection output (measurement only, no judgment)."""

    detected: bool = False
    reliable: bool = True
    types: list[str] = []
    messages: list[str] = []
    trunk_lean_sideways_deg: float = 0.0
    trunk_lean_depth_deg: float = 0.0
    shoulder_elevation_delta: float = 0.0


class CompletedRepetition(BaseModel):
    """Summary of one completed repetition cycle."""

    rep_number: int
    duration_s: float
    min_angle_deg: float
    max_angle_deg: float
    rom_deg: float
    compensatory_types: list[str] = []
    classification: str = "Correct"
    feedback: str | None = None


class FeatureExtractionResult(BaseModel):
    """Real-time output containing all 6 extracted movement features."""

    timestamp_ms: float
    joint_angle_deg: float
    raw_joint_angle_deg: float
    min_angle_deg: float
    max_angle_deg: float
    rom_deg: float
    angular_velocity_deg_s: float
    angular_speed_deg_s: float = 0.0
    movement_duration_s: float
    last_completed_duration_s: float
    compensatory: CompensatoryMovementStatus
    repetition_count: int
    repetition_phase: RepetitionPhase
    completed_repetition: CompletedRepetition | None = None
    exercise_match: bool = True
    feedback_message: str | None = None
