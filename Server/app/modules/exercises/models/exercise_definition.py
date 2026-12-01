from pydantic import BaseModel


class CameraSetupGuide(BaseModel):
    """Recommended camera placement and environment settings."""

    distance_m: str
    angle_deg: str
    lighting_lux: str
    framing_notes: str


class ExerciseDefinition(BaseModel):
    """Biomechanical definition and user instructions for a supported exercise."""

    id: str
    name: str
    description: str
    target_landmarks: list[str]
    standing_posture: str
    execution_steps: list[str]
    camera_setup: CameraSetupGuide
    illustration_url: str
    default_side: str = "right"
