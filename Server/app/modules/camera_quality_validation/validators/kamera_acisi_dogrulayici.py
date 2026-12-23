from app.modules.camera_quality_validation.models.validation_result import CriterionResult

MIN_ANGLE_DEG = 0.0
MAX_ANGLE_DEG = 45.0


def validate_camera_angle(angle_deg: float | None = None) -> CriterionResult:
    """Validate camera placement angle (0° - 45°) when a calibrated measurement is provided."""
    if angle_deg is None:
        return CriterionResult(
            name="camera_angle",
            label="Kamera Açısı",
            status="NOT_MEASURABLE",
            message="Kamera açısı tekil 2D görüntüden kalibrasyon olmadan ölçülemiyor.",
            instruction="Kamerayı tam karşınıza veya en fazla 45° açıya yerleştirin.",
            measured_value=None,
            unit="°",
        )

    if angle_deg < MIN_ANGLE_DEG or angle_deg > MAX_ANGLE_DEG:
        return CriterionResult(
            name="camera_angle",
            label="Kamera Açısı",
            status="INVALID",
            message="Kamera açısı uygun değil. Lütfen kamerayı karşınıza alın veya yönünü düzeltin.",
            instruction="Kamerayı tam karşınıza (0° - 45°) konumlandırın.",
            measured_value=round(angle_deg, 1),
            unit="°",
        )

    return CriterionResult(
        name="camera_angle",
        label="Kamera Açısı",
        status="VALID",
        message="Kamera açısı uygun.",
        measured_value=round(angle_deg, 1),
        unit="°",
    )
