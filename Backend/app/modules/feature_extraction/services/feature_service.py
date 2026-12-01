import math
import time
from typing import Any, Optional, Sequence

from app.core.constants import DEFAULT_MIN_LANDMARK_VISIBILITY
from app.modules.feature_extraction.models.movement_features import (
    BodySide,
    CompensatoryFeatures,
    ExerciseType,
    JointAngleResult,
    KinematicFrameFeatures,
    MovementTrajectoryMetrics,
)
from app.modules.feature_extraction.services.angle_calculator import (
    calculate_elbow_angle,
    calculate_shoulder_angle,
    calculate_shoulder_elevation,
    calculate_trunk_tilt,
)


class FeatureService:
    """Service providing kinematic feature extraction, ROM, angular velocity, and 2D compensation analysis."""

    def __init__(self, default_min_visibility: float = DEFAULT_MIN_LANDMARK_VISIBILITY) -> None:
        self.default_min_visibility = default_min_visibility

    @staticmethod
    def calculate_rom(min_angle: float, max_angle: float) -> float:
        """Calculates Range of Motion (ROM = θ_max - θ_min).

        Args:
            min_angle: Minimum observed angle in degrees.
            max_angle: Maximum observed angle in degrees.

        Returns:
            ROM in degrees (>= 0.0).

        Raises:
            ValueError: If angles are non-finite or max_angle < min_angle.
        """
        if not math.isfinite(min_angle) or not math.isfinite(max_angle):
            raise ValueError(f"Angles must be finite numbers. Got: min={min_angle}, max={max_angle}")

        if max_angle < min_angle:
            raise ValueError(
                f"Maximum angle ({max_angle}°) cannot be strictly less than minimum angle ({min_angle}°)."
            )

        return round(max_angle - min_angle, 2)

    @staticmethod
    def calculate_angular_velocity(
        current_angle: float,
        previous_angle: float,
        current_timestamp: float,
        previous_timestamp: float,
    ) -> float:
        """Calculates instantaneous angular velocity: |Δθ| / Δt in degrees per second.

        Args:
            current_angle: Angle at current timestamp (degrees).
            previous_angle: Angle at previous timestamp (degrees).
            current_timestamp: Current time in seconds.
            previous_timestamp: Previous time in seconds.

        Returns:
            Angular velocity in degrees per second (>= 0.0).

        Raises:
            ValueError: If timestamps or angles are non-finite, or Δt <= 0.
        """
        for val in (current_angle, previous_angle, current_timestamp, previous_timestamp):
            if not math.isfinite(val):
                raise ValueError(f"All parameters must be finite numbers. Received non-finite value: {val}")

        delta_t = current_timestamp - previous_timestamp
        if delta_t <= 0.0:
            raise ValueError(
                f"Invalid non-positive time delta: Δt = {delta_t:.6f}s. "
                "Current timestamp must be strictly greater than previous timestamp."
            )

        delta_angle = abs(current_angle - previous_angle)
        angular_velocity = delta_angle / delta_t

        return round(angular_velocity, 2)

    def extract_frame_features(
        self,
        landmarks: Sequence[Any],
        exercise_type: ExerciseType = ExerciseType.ELBOW_FLEXION,
        side: BodySide = BodySide.RIGHT,
        timestamp: Optional[float] = None,
        aspect_ratio: float = 1.0,
        min_visibility_threshold: Optional[float] = None,
    ) -> KinematicFrameFeatures:
        """Extracts complete kinematic features from a single frame's 33 landmarks.

        Args:
            landmarks: Sequence of 33 MediaPipe landmarks.
            exercise_type: Elbow Flexion or Shoulder Flexion.
            side: Left or Right body side.
            timestamp: Frame timestamp in seconds (defaults to current system time).
            aspect_ratio: Camera aspect ratio (width / height). Defaults to 1.0.
            min_visibility_threshold: Minimum visibility threshold.

        Returns:
            KinematicFrameFeatures including joint angle, compensations, and reliability status.
        """
        active_threshold = (
            min_visibility_threshold
            if min_visibility_threshold is not None
            else self.default_min_visibility
        )
        frame_time = timestamp if timestamp is not None else time.time()

        # 1. Primary Joint Angle
        if exercise_type == ExerciseType.ELBOW_FLEXION:
            primary_angle: JointAngleResult = calculate_elbow_angle(
                landmarks=landmarks,
                side=side,
                aspect_ratio=aspect_ratio,
                min_visibility_threshold=active_threshold,
            )
        else:
            primary_angle = calculate_shoulder_angle(
                landmarks=landmarks,
                side=side,
                aspect_ratio=aspect_ratio,
                min_visibility_threshold=active_threshold,
            )

        # 2. Compensatory Features (Reliable in 2D)
        detected_compensations: list[str] = []

        # 2a. Trunk Lateral Tilt
        tilt_deg, is_trunk_comp, _, trunk_warn = calculate_trunk_tilt(
            landmarks=landmarks,
            aspect_ratio=aspect_ratio,
            min_visibility_threshold=active_threshold,
        )
        if is_trunk_comp:
            detected_compensations.append(f"Gövde eğilmesi tespit edildi ({tilt_deg}° > 10.0°)")

        # 2b. Shoulder Elevation / Asymmetry
        elev_deg, is_sh_elev, _, sh_warn = calculate_shoulder_elevation(
            landmarks=landmarks,
            aspect_ratio=aspect_ratio,
            min_visibility_threshold=active_threshold,
        )
        if is_sh_elev:
            detected_compensations.append(f"Omuz yükselmesi / asimetrisi tespit edildi ({elev_deg}° > 10.0°)")

        # 2c. Early Elbow Flexion (Applicable only during Shoulder Flexion)
        elbow_early_deg: Optional[float] = None
        is_elbow_early = False
        if exercise_type == ExerciseType.SHOULDER_FLEXION:
            active_elbow = calculate_elbow_angle(
                landmarks=landmarks,
                side=side,
                aspect_ratio=aspect_ratio,
                min_visibility_threshold=active_threshold,
            )
            elbow_early_deg = active_elbow.flexion_angle
            # During shoulder flexion, arm should remain extended (flexion < 25°)
            if elbow_early_deg > 25.0:
                is_elbow_early = True
                detected_compensations.append(
                    f"Erken dirsek bükülmesi tespit edildi ({elbow_early_deg}° > 25.0°)"
                )

        compensations = CompensatoryFeatures(
            trunk_lateral_tilt_deg=tilt_deg,
            is_trunk_compensating=is_trunk_comp,
            shoulder_elevation_deg=elev_deg,
            is_shoulder_elevating=is_sh_elev,
            elbow_early_flexion_deg=elbow_early_deg,
            is_elbow_early_flexing=is_elbow_early,
            detected_compensations=detected_compensations,
        )

        return KinematicFrameFeatures(
            timestamp=round(frame_time, 4),
            exercise_type=exercise_type,
            side=side,
            primary_joint_angle=primary_angle,
            compensations=compensations,
            aspect_ratio_applied=round(aspect_ratio, 4),
        )


class TrajectoryTracker:
    """Accumulates frame features across an exercise repetition to compute trajectory metrics."""

    def __init__(self, exercise_type: ExerciseType, side: BodySide) -> None:
        self.exercise_type = exercise_type
        self.side = side
        self.angles: list[float] = []
        self.timestamps: list[float] = []
        self.velocities: list[float] = []
        self.reliabilities: list[bool] = []

    def add_frame(self, flexion_angle: float, timestamp: float, is_reliable: bool = True) -> float:
        """Adds a frame measurement and returns instantaneous angular velocity."""
        velocity = 0.0
        if self.timestamps:
            prev_angle = self.angles[-1]
            prev_time = self.timestamps[-1]
            delta_t = timestamp - prev_time
            if delta_t > 0:
                velocity = FeatureService.calculate_angular_velocity(
                    current_angle=flexion_angle,
                    previous_angle=prev_angle,
                    current_timestamp=timestamp,
                    previous_timestamp=prev_time,
                )
                self.velocities.append(velocity)

        self.angles.append(flexion_angle)
        self.timestamps.append(timestamp)
        self.reliabilities.append(is_reliable)

        return velocity

    def compute_metrics(self) -> MovementTrajectoryMetrics:
        """Computes summary trajectory metrics over all accumulated frames."""
        if not self.angles:
            raise ValueError("No frames recorded in trajectory tracker.")

        min_ang = min(self.angles)
        max_ang = max(self.angles)
        rom = FeatureService.calculate_rom(min_ang, max_ang)
        duration = round(self.timestamps[-1] - self.timestamps[0], 3) if len(self.timestamps) > 1 else 0.0

        inst_vel = self.velocities[-1] if self.velocities else 0.0
        peak_vel = max(self.velocities) if self.velocities else 0.0
        avg_vel = round(sum(self.velocities) / len(self.velocities), 2) if self.velocities else 0.0

        all_reliable = all(self.reliabilities)

        return MovementTrajectoryMetrics(
            exercise_type=self.exercise_type,
            side=self.side,
            min_flexion_angle=round(min_ang, 2),
            max_flexion_angle=round(max_ang, 2),
            range_of_motion=rom,
            duration_seconds=duration,
            instantaneous_angular_velocity=inst_vel,
            peak_angular_velocity=peak_vel,
            average_angular_velocity=avg_vel,
            is_rom_reliable=all_reliable,
            sample_count=len(self.angles),
        )
