from app.modules.camera_quality_validation.models.validation_result import CriterionResult

MIN_DISTANCE_M = 1.5
MAX_DISTANCE_M = 2.8


def validate_distance(distance_m: float | None = None) -> CriterionResult:
    """Validate camera distance (1.5 - 2.8 m) when a calibrated measurement is provided."""
    if distance_m is None:
        return CriterionResult(
            name="camera_distance",
            label="Kamera Mesafesi",
            status="NOT_MEASURABLE",
            message="Mesafe standart web kamerasından doğrudan metre olarak ölçülemiyor.",
            instruction="Lütfen kameradan yaklaşık 1.5 - 2.8 metre uzakta durun ve üst vücudunuzun kadraja sığdığından emin olun.",
            measured_value=None,
            unit="m",
        )

    if distance_m < MIN_DISTANCE_M:
        return CriterionResult(
            name="camera_distance",
            label="Kamera Mesafesi",
            status="INVALID",
            message="Kameraya çok yakınsınız. Lütfen biraz uzaklaşın.",
            instruction="Önerilen mesafe: 1.5 - 2.8 metre.",
            measured_value=round(distance_m, 2),
            unit="m",
        )

    if distance_m > MAX_DISTANCE_M:
        return CriterionResult(
            name="camera_distance",
            label="Kamera Mesafesi",
            status="INVALID",
            message="Kameradan çok uzaksınız. Lütfen biraz yaklaşın.",
            instruction="Önerilen mesafe: 1.5 - 2.8 metre.",
            measured_value=round(distance_m, 2),
            unit="m",
        )

    return CriterionResult(
        name="camera_distance",
        label="Kamera Mesafesi",
        status="VALID",
        message="Kamerayla aranızdaki mesafe uygun.",
        measured_value=round(distance_m, 2),
        unit="m",
    )
