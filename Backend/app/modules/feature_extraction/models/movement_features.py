from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field

from app.modules.pose_estimation.models.landmark import LandmarkPoint


class BodySide(str, Enum):
    """Side of the body being evaluated."""
    LEFT = "left"
    RIGHT = "right"


class ExerciseType(str, Enum):
    """Supported rehabilitation exercises."""
    ELBOW_FLEXION = "elbow_flexion"
    SHOULDER_FLEXION = "shoulder_flexion"


class JointAngleResult(BaseModel):
    """Result of a 2D joint angle calculation."""
    joint_name: str = Field(..., description="Anatomical joint name (e.g. elbow, shoulder)")
    side: BodySide = Field(..., description="Active side (left or right)")
    internal_angle: float = Field(
        ...,
        description="Geometric angle (0°-180°) between connected bone segments. (e.g. Elbow extended ≈ 180°, flexed ≈ 40°)",
    )
    flexion_angle: float = Field(
        ...,
        description="Clinical flexion angle (0°-180°) from anatomical neutral zero. (Elbow: 180° - internal; Shoulder: angle from downward torso line)",
    )
    is_reliable: bool = Field(
        ...,
        description="True if all participating landmarks meet the visibility threshold (>= 0.65)",
    )
    min_visibility: float = Field(
        ...,
        description="Lowest visibility score among the landmarks used in the angle calculation",
    )
    warning_message: Optional[str] = Field(
        default=None,
        description="Warning message if visibility is low or tracking is compromised",
    )


class CompensatoryFeatures(BaseModel):
    """Biomechanical compensation indicators reliably measurable in 2D."""
    trunk_lateral_tilt_deg: float = Field(
        ...,
        description="Angle in degrees between the spine line and the true vertical axis (ideal ≈ 0°)",
    )
    is_trunk_compensating: bool = Field(
        ...,
        description="True if trunk tilt exceeds acceptable threshold (> 10°)",
    )
    shoulder_elevation_deg: float = Field(
        ...,
        description="Tilt angle in degrees of the shoulder-to-shoulder line from horizontal (ideal ≈ 0°)",
    )
    is_shoulder_elevating: bool = Field(
        ...,
        description="True if shoulder asymmetry/elevation exceeds threshold (> 10°)",
    )
    elbow_early_flexion_deg: Optional[float] = Field(
        default=None,
        description="Elbow flexion angle observed during shoulder flexion exercise",
    )
    is_elbow_early_flexing: bool = Field(
        default=False,
        description="True if elbow flexes excessively (> 25°) during shoulder flexion",
    )
    detected_compensations: list[str] = Field(
        default_factory=list,
        description="List of detected compensatory movement descriptions",
    )


class KinematicFrameFeatures(BaseModel):
    """Kinematic feature vector for a single processed video frame."""
    timestamp: float = Field(..., description="Timestamp in seconds")
    exercise_type: ExerciseType = Field(..., description="Target exercise evaluated")
    side: BodySide = Field(..., description="Active body side")
    primary_joint_angle: JointAngleResult = Field(
        ..., description="Calculated angle for the primary target joint"
    )
    compensations: CompensatoryFeatures = Field(
        ..., description="Detected compensatory movement metrics"
    )
    aspect_ratio_applied: float = Field(
        ..., description="Camera aspect ratio applied during vector normalization"
    )


class MovementTrajectoryMetrics(BaseModel):
    """Aggregated kinematic metrics computed across a movement trajectory."""
    exercise_type: ExerciseType
    side: BodySide
    min_flexion_angle: float
    max_flexion_angle: float
    range_of_motion: float = Field(
        ..., description="ROM = max_flexion_angle - min_flexion_angle"
    )
    duration_seconds: float
    instantaneous_angular_velocity: float = Field(
        ..., description="Angular velocity in degrees per second (|Δθ| / Δt)"
    )
    peak_angular_velocity: float = Field(..., description="Peak angular velocity recorded in deg/s")
    average_angular_velocity: float = Field(..., description="Mean angular velocity across the trial in deg/s")
    is_rom_reliable: bool
    sample_count: int


class FeatureExtractionRequest(BaseModel):
    """Request payload for extracting kinematic features from landmark data."""
    landmarks: list[LandmarkPoint] = Field(
        ..., description="List of 33 MediaPipe landmarks extracted from a frame"
    )
    exercise_type: ExerciseType = Field(
        default=ExerciseType.ELBOW_FLEXION,
        description="Exercise to extract features for",
    )
    side: BodySide = Field(
        default=BodySide.RIGHT,
        description="Active side of the body (left or right)",
    )
    aspect_ratio: Optional[float] = Field(
        default=None,
        description="Optional camera aspect ratio (width/height). Defaults to 16/9 or image dims if provided.",
    )
    image_width: Optional[int] = Field(default=None, description="Optional image width in pixels")
    image_height: Optional[int] = Field(default=None, description="Optional image height in pixels")
    timestamp: Optional[float] = Field(
        default=None,
        description="Optional timestamp in seconds (defaults to current time)",
    )
    min_visibility_threshold: float = Field(
        default=0.65,
        description="Minimum visibility threshold (default 0.65)",
    )


class AngularVelocityRequest(BaseModel):
    """Request payload for computing angular velocity and ROM between two states."""
    current_angle: float = Field(..., description="Current joint angle in degrees")
    previous_angle: float = Field(..., description="Previous joint angle in degrees")
    current_timestamp: float = Field(..., description="Current timestamp in seconds")
    previous_timestamp: float = Field(..., description="Previous timestamp in seconds")
    min_angle_observed: Optional[float] = Field(
        default=None, description="Optional lowest angle recorded so far"
    )
    max_angle_observed: Optional[float] = Field(
        default=None, description="Optional highest angle recorded so far"
    )


class AngularVelocityResult(BaseModel):
    """Result of angular velocity and ROM computation."""
    angular_velocity: float = Field(
        ..., description="Angular velocity in degrees per second (|Δθ| / Δt)"
    )
    delta_angle: float = Field(..., description="Signed angle change (current - previous)")
    delta_time: float = Field(..., description="Time difference in seconds (t_curr - t_prev)")
    range_of_motion: float = Field(
        ..., description="Computed Range of Motion (max_angle - min_angle)"
    )
