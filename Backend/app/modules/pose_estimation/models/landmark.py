from typing import Optional
from pydantic import BaseModel, Field


class LandmarkPoint(BaseModel):
    """Represents a single 2D/3D skeletal landmark detected by MediaPipe."""

    id: int = Field(..., description="Landmark index (0 to 32)")
    name: str = Field(..., description="Anatomical landmark name (e.g. LEFT_ELBOW)")
    x: float = Field(..., description="Normalized horizontal coordinate [0.0, 1.0]")
    y: float = Field(..., description="Normalized vertical coordinate [0.0, 1.0]")
    z: float = Field(..., description="Estimated depth coordinate relative to the hips")
    visibility: float = Field(
        ..., description="Confidence score that the landmark is visible [0.0, 1.0]"
    )
    presence: float = Field(
        default=0.0,
        description="Confidence score that the landmark exists in the frame [0.0, 1.0]",
    )
    is_visible: bool = Field(
        ...,
        description="True if visibility meets or exceeds the configured threshold (default 0.65)",
    )


class PoseEstimationResult(BaseModel):
    """Output model for MediaPipe Pose Landmarker."""

    detected: bool = Field(
        ..., description="True if at least one human pose was detected in the frame"
    )
    landmarks_count: int = Field(
        ..., description="Total number of landmarks returned (33 if detected, 0 otherwise)"
    )
    landmarks: list[LandmarkPoint] = Field(
        default_factory=list, description="List of 33 anatomical landmarks"
    )
    min_visibility_threshold: float = Field(
        default=0.65,
        description="The visibility threshold applied during this evaluation",
    )
    all_required_visible: bool = Field(
        default=False,
        description="True if all critical upper-body exercise landmarks meet the visibility threshold",
    )
    warning_message: Optional[str] = Field(
        default=None,
        description="Technical warning message if tracking is lost or visibility is low",
    )
    latency_ms: float = Field(
        default=0.0, description="Inference latency in milliseconds"
    )


class PoseEstimateRequest(BaseModel):
    """Input payload for pose estimation API."""

    image_base64: str = Field(
        ...,
        description="Base64-encoded image string (raw base64 or data:image/...;base64,... URL)",
    )
    min_visibility: Optional[float] = Field(
        default=None,
        description="Optional override for minimum visibility threshold (defaults to 0.65)",
    )
