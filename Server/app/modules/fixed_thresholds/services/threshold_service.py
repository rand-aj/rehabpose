from app.modules.fixed_thresholds.models.threshold_config import ThresholdConfig

_DEFAULT_THRESHOLDS: dict[str, ThresholdConfig] = {
    "elbow_flexion": ThresholdConfig(
        exercise_id="elbow_flexion",
        start_angle_max=25.0,
        target_peak_angle=130.0,
        min_rom=105.0,
        incomplete_peak_ratio=0.5,
        min_duration_s=0.6,
        max_duration_s=12.0,
        stall_timeout_s=4.0,
        max_trunk_lean_deg=15.0,
        max_shoulder_elevation_ratio=0.12,
        max_elbow_flexion_deg=None,
    ),
    "shoulder_flexion": ThresholdConfig(
        exercise_id="shoulder_flexion",
        start_angle_max=25.0,
        target_peak_angle=150.0,
        min_rom=125.0,
        incomplete_peak_ratio=0.5,
        min_duration_s=0.8,
        max_duration_s=12.0,
        stall_timeout_s=4.0,
        max_trunk_lean_deg=15.0,
        max_shoulder_elevation_ratio=0.12,
        max_elbow_flexion_deg=35.0,
    ),
}


class ThresholdService:
    """Provides standardized fixed biomechanical thresholds per exercise."""

    def get_thresholds(self, exercise_id: str) -> ThresholdConfig | None:
        return _DEFAULT_THRESHOLDS.get(exercise_id)

    def list_thresholds(self) -> list[ThresholdConfig]:
        return list(_DEFAULT_THRESHOLDS.values())
