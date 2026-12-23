from app.core.constants import LANDMARK_INDICES, MIN_LANDMARK_VISIBILITY
from app.modules.camera_quality_validation.models.validation_result import CriterionResult
from app.modules.pose_estimation.models.landmark import Landmark2D

_EXERCISE_REQUIRED_PARTS: dict[str, list[str]] = {
    "elbow_flexion": ["shoulder", "elbow", "wrist"],
    "shoulder_flexion": ["hip", "shoulder", "elbow"],
}

_PART_MESSAGES: dict[str, str] = {
    "shoulder": "Omzunuz net görünmüyor. Lütfen duruşunuzu düzeltin.",
    "elbow": "Dirseğiniz net görünmüyor. Lütfen kolunuzu tamamen gösterin.",
    "wrist": "Bileğiniz net görünmüyor. Lütfen kolunuzu kamera kadrajına alın.",
    "hip": "Kalçanız net görünmüyor. Lütfen konumunuzu ayarlayın.",
}


def get_required_parts_for_exercise(exercise_id: str) -> list[str]:
    """Return anatomical part names required for the given exercise."""
    return _EXERCISE_REQUIRED_PARTS.get(exercise_id, ["shoulder", "elbow", "wrist"])


def get_required_indices_for_exercise(exercise_id: str, side: str) -> list[int]:
    """Return MediaPipe Pose indices required for the given exercise and arm side."""
    return [
        LANDMARK_INDICES[f"{side}_{part}"]
        for part in get_required_parts_for_exercise(exercise_id)
    ]


def validate_landmark_visibility(
    landmarks: list[Landmark2D],
    exercise_id: str,
    side: str = "right",
    min_visibility: float = MIN_LANDMARK_VISIBILITY,
) -> CriterionResult:
    """Verify all required exercise landmarks have Visibility >= 0.65."""
    if not landmarks:
        return CriterionResult(
            name="landmark_visibility",
            label="Nokta Görünürlüğü",
            status="NOT_MEASURABLE",
            message="Vücut noktaları algılanamadı.",
            instruction="Lütfen kameranın karşısına geçin ve üst vücudunuzu gösterin.",
        )

    by_idx = {lm.index: lm for lm in landmarks}
    parts = get_required_parts_for_exercise(exercise_id)
    weak_parts: list[str] = []
    vis_scores: list[float] = []

    for part in parts:
        idx = LANDMARK_INDICES[f"{side}_{part}"]
        lm = by_idx.get(idx)
        if lm is None or lm.visibility < min_visibility:
            weak_parts.append(part)
        if lm is not None:
            vis_scores.append(lm.visibility)

    min_found = round(min(vis_scores), 2) if vis_scores else 0.0

    if weak_parts:
        messages = [_PART_MESSAGES[p] for p in weak_parts if p in _PART_MESSAGES]
        return CriterionResult(
            name="landmark_visibility",
            label="Nokta Görünürlüğü",
            status="INVALID",
            message=" ".join(messages),
            instruction=f"Tüm gerekli noktalar için görünürlük >= {min_visibility:.2f} olmalıdır.",
            measured_value=min_found,
            unit="vis",
        )

    return CriterionResult(
        name="landmark_visibility",
        label="Nokta Görünürlüğü",
        status="VALID",
        message="Tüm gerekli vücut noktaları net şekilde algılanıyor.",
        measured_value=min_found,
        unit="vis",
    )
