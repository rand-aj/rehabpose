from pydantic import BaseModel


class MovementPrediction(BaseModel):
    """Binary classification output from the 3D Random Forest model."""

    label: str
    confidence: float
    probabilities: dict[str, float]
