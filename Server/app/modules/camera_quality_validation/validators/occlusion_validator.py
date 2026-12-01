from app.modules.camera_quality_validation.models.validation_result import CriterionResult
from app.modules.pose_estimation.models.landmark import Landmark2D


def validate_occlusion(
    landmarks: list[Landmark2D],
    required_indices: list[int],
    occlusion_ratio_pct: float | None = None,
) -> CriterionResult:
    """Detect missing/out-of-frame required landmarks or explicit occlusion percentage."""
    if occlusion_ratio_pct is not None:
        if occlusion_ratio_pct > 0.0:
            return CriterionResult(
                name="partial_occlusion",
                label="Kısmi Kapanma",
                status="INVALID",
                message="Vücudunuzun bir kısmını kapatan bir engel var. Lütfen engeli kaldırın.",
                instruction="Vücudunuzun ve kollarınızın tamamen göründüğünden emin olun.",
                measured_value=round(occlusion_ratio_pct, 1),
                unit="%",
            )
        return CriterionResult(
            name="partial_occlusion",
            label="Kısmi Kapanma",
            status="VALID",
            message="Vücudunuz kameranın önünde uygun şekilde görünüyor.",
            measured_value=0.0,
            unit="%",
        )

    if not landmarks:
        return CriterionResult(
            name="partial_occlusion",
            label="Kısmi Kapanma",
            status="NOT_MEASURABLE",
            message="Vücut noktaları algılanamadığı için kapanma durumu ölçülemiyor.",
            instruction="Lütfen kameranın görüş alanına girin.",
        )

    by_idx = {lm.index: lm for lm in landmarks}
    out_of_frame = [
        idx
        for idx in required_indices
        if idx not in by_idx
        or not (0.0 <= by_idx[idx].x <= 1.0 and 0.0 <= by_idx[idx].y <= 1.0)
    ]
    if out_of_frame:
        return CriterionResult(
            name="partial_occlusion",
            label="Kısmi Kapanma",
            status="INVALID",
            message="Vücudunuzun bir kısmı net görünmüyor veya kadraj dışında. Lütfen tüm vücudunuzun ve kollarınızın göründüğünden emin olun.",
            instruction="Kameradan biraz uzaklaşıp kadrajın ortasında durun.",
        )

    return CriterionResult(
        name="partial_occlusion",
        label="Kısmi Kapanma",
        status="VALID",
        message="Vücudunuz kameranın önünde uygun şekilde görünüyor.",
    )
