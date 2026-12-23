from typing import Any

from app.core.constants import detect_active_side
from app.modules.camera_quality_validation.models.validation_result import (
    CameraQualityReport,
    CriterionResult,
    ValidationStatus,
)
from app.modules.camera_quality_validation.validators.kamera_acisi_dogrulayici import (
    validate_camera_angle,
)
from app.modules.camera_quality_validation.validators.kamera_mesafesi_dogrulayici import (
    validate_distance,
)
from app.modules.camera_quality_validation.validators.eklem_noktasi_gorunurlugu_dogrulayici import (
    get_required_indices_for_exercise,
    validate_landmark_visibility,
)
from app.modules.camera_quality_validation.validators.isik_kosullari_dogrulayici import (
    validate_lighting,
)
from app.modules.camera_quality_validation.validators.kismi_ortulme_dogrulayici import (
    validate_occlusion,
)
from app.modules.pose_estimation.models.landmark import Landmark2D


class CameraQualityService:
    """Aggregates all 5 camera quality validators with temporal alert stabilization."""

    def __init__(self, stability_frames: int = 3) -> None:
        self._stability_frames = max(1, stability_frames)
        self._streaks: dict[str, dict[str, int]] = {}
        self._stable_reports: dict[str, CameraQualityReport] = {}

    def reset(self, stream_key: str = "default") -> None:
        self._streaks.pop(stream_key, None)
        self._stable_reports.pop(stream_key, None)

    def evaluate(
        self,
        exercise_id: str,
        landmarks: list[Landmark2D],
        side: str | None = None,
        distance_m: float | None = None,
        camera_angle_deg: float | None = None,
        lux: float | None = None,
        bgr_frame: Any = None,
        occlusion_ratio_pct: float | None = None,
        stream_key: str | None = None,
    ) -> CameraQualityReport:
        """Evaluate all 5 criteria; optionally apply multi-frame alert stabilization."""
        active_side = side or (
            detect_active_side({lm.index: lm for lm in landmarks})
            if landmarks
            else "right"
        )
        req_indices = get_required_indices_for_exercise(exercise_id, active_side)

        criteria: list[CriterionResult] = [
            validate_distance(distance_m),
            validate_camera_angle(camera_angle_deg),
            validate_lighting(lux=lux, bgr_frame=bgr_frame),
            validate_occlusion(
                landmarks=landmarks,
                required_indices=req_indices,
                occlusion_ratio_pct=occlusion_ratio_pct,
            ),
            validate_landmark_visibility(
                landmarks=landmarks,
                exercise_id=exercise_id,
                side=active_side,
            ),
        ]

        has_invalid = any(c.status == "INVALID" for c in criteria)
        mandatory_ok = all(
            c.status == "VALID"
            for c in criteria
            if c.name in ("partial_occlusion", "landmark_visibility")
        )
        can_start = (not has_invalid) and mandatory_ok

        overall_status: ValidationStatus
        if has_invalid:
            overall_status = "INVALID"
        elif mandatory_ok:
            overall_status = "VALID"
        else:
            overall_status = "NOT_MEASURABLE"

        alerts = [c.message for c in criteria if c.status == "INVALID"]
        if can_start:
            summary = "Kamera kurulumu tamamlandı. Artık egzersize başlayabilirsiniz."
        elif alerts:
            summary = alerts[0]
        else:
            summary = "Kamera görüntüsü ve vücut noktaları bekleniyor."

        report = CameraQualityReport(
            can_start_exercise=can_start,
            overall_status=overall_status,
            summary_message=summary,
            criteria=criteria,
            alerts=alerts,
        )

        if stream_key is None or self._stability_frames <= 1:
            return report

        return self._stabilize(stream_key, report)

    def _stabilize(
        self, stream_key: str, current: CameraQualityReport
    ) -> CameraQualityReport:
        prev = self._stable_reports.get(stream_key)
        if prev is None:
            self._stable_reports[stream_key] = current
            self._streaks[stream_key] = {}
            return current

        streaks = self._streaks.setdefault(stream_key, {})
        key = f"{current.overall_status}:{current.can_start_exercise}:{len(current.alerts)}"
        if (
            prev.overall_status == current.overall_status
            and prev.can_start_exercise == current.can_start_exercise
        ):
            streaks.clear()
            self._stable_reports[stream_key] = current
            return current

        streaks[key] = streaks.get(key, 0) + 1
        if streaks[key] >= self._stability_frames:
            streaks.clear()
            self._stable_reports[stream_key] = current
            return current

        return prev
