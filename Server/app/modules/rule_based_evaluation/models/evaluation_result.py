from typing import Literal
from pydantic import BaseModel

ClassificationLabel = Literal["Correct", "Incorrect", "Incomplete"]


class RuleEvaluationResult(BaseModel):
    """Rule-based evaluation outcome for a single repetition."""

    classification: ClassificationLabel
    reference_mode: Literal["fixed", "personalized"] = "fixed"
    rom_deg: float
    target_rom_deg: float
    reasons: list[str] = []
