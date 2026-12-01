from typing import Literal
from pydantic import BaseModel

ValidationStatus = Literal["VALID", "INVALID", "NOT_MEASURABLE"]


class CriterionResult(BaseModel):
    """Unified validation result for a single camera quality criterion."""

    name: str
    label: str
    status: ValidationStatus
    message: str
    instruction: str | None = None
    measured_value: float | None = None
    unit: str | None = None


class CameraQualityReport(BaseModel):
    """Aggregated camera quality validation report across all 5 criteria."""

    can_start_exercise: bool
    overall_status: ValidationStatus
    summary_message: str
    criteria: list[CriterionResult]
    alerts: list[str] = []
