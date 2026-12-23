import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.core.constants import LANDMARK_INDICES
from app.modules.camera_quality_validation.services.camera_quality_service import (
    CameraQualityService,
)
from app.modules.camera_quality_validation.validators.kamera_acisi_dogrulayici import (
    validate_camera_angle,
)
from app.modules.camera_quality_validation.validators.kamera_mesafesi_dogrulayici import (
    validate_distance,
)
from app.modules.camera_quality_validation.validators.eklem_noktasi_gorunurlugu_dogrulayici import (
    validate_landmark_visibility,
)
from app.modules.camera_quality_validation.validators.isik_kosullari_dogrulayici import (
    validate_lighting,
)
from app.modules.camera_quality_validation.validators.kismi_ortulme_dogrulayici import (
    validate_occlusion,
)
from app.modules.pose_estimation.models.landmark import Landmark2D


def _make_elbow_landmarks(vis: float = 0.90, x_offset: float = 0.0) -> list[Landmark2D]:
    return [
        Landmark2D(index=LANDMARK_INDICES["right_shoulder"], x=0.55 + x_offset, y=0.3, z=0.0, visibility=vis),
        Landmark2D(index=LANDMARK_INDICES["right_elbow"], x=0.55 + x_offset, y=0.5, z=0.0, visibility=vis),
        Landmark2D(index=LANDMARK_INDICES["right_wrist"], x=0.55 + x_offset, y=0.7, z=0.0, visibility=vis),
        Landmark2D(index=LANDMARK_INDICES["right_hip"], x=0.55 + x_offset, y=0.7, z=0.0, visibility=vis),
    ]


class TestCameraQualityValidation(unittest.TestCase):
    def test_camera_distance_cases(self):
        self.assertEqual(validate_distance(1.2).status, "INVALID")
        self.assertEqual(validate_distance(2.0).status, "VALID")
        self.assertEqual(validate_distance(3.2).status, "INVALID")
        self.assertEqual(validate_distance(None).status, "NOT_MEASURABLE")

    def test_camera_angle_cases(self):
        self.assertEqual(validate_camera_angle(0.0).status, "VALID")
        self.assertEqual(validate_camera_angle(45.0).status, "VALID")
        self.assertEqual(validate_camera_angle(-5.0).status, "INVALID")
        self.assertEqual(validate_camera_angle(55.0).status, "INVALID")
        self.assertEqual(validate_camera_angle(None).status, "NOT_MEASURABLE")

    def test_lighting_cases(self):
        self.assertEqual(validate_lighting(lux=30.0).status, "INVALID")
        self.assertEqual(validate_lighting(lux=300.0).status, "VALID")
        self.assertEqual(validate_lighting(lux=1500.0).status, "INVALID")
        self.assertEqual(validate_lighting(lux=None, bgr_frame=None).status, "NOT_MEASURABLE")

    def test_partial_occlusion_cases(self):
        req = [12, 14, 16]
        lms = _make_elbow_landmarks(vis=0.90)
        self.assertEqual(validate_occlusion(lms, req, occlusion_ratio_pct=0.0).status, "VALID")
        self.assertEqual(validate_occlusion(lms, req, occlusion_ratio_pct=25.0).status, "INVALID")
        self.assertEqual(validate_occlusion(lms, req, occlusion_ratio_pct=50.0).status, "INVALID")
        # Out-of-frame / occluded key landmark
        out_lms = _make_elbow_landmarks(vis=0.90, x_offset=0.6)
        self.assertEqual(validate_occlusion(out_lms, req).status, "INVALID")
        # No landmarks
        self.assertEqual(validate_occlusion([], req).status, "NOT_MEASURABLE")

    def test_landmark_visibility_cases(self):
        self.assertEqual(validate_landmark_visibility(_make_elbow_landmarks(0.90), "elbow_flexion", "right").status, "VALID")
        self.assertEqual(validate_landmark_visibility(_make_elbow_landmarks(0.80), "elbow_flexion", "right").status, "VALID")
        self.assertEqual(validate_landmark_visibility(_make_elbow_landmarks(0.65), "elbow_flexion", "right").status, "VALID")
        self.assertEqual(validate_landmark_visibility(_make_elbow_landmarks(0.40), "elbow_flexion", "right").status, "INVALID")
        self.assertEqual(validate_landmark_visibility([], "elbow_flexion", "right").status, "NOT_MEASURABLE")

    def test_integrated_service_and_alert_stabilization(self):
        svc = CameraQualityService(stability_frames=2)
        bad_lms = _make_elbow_landmarks(0.40)
        good_lms = _make_elbow_landmarks(0.90)

        r1 = svc.evaluate("elbow_flexion", bad_lms, side="right", stream_key="k1")
        self.assertFalse(r1.can_start_exercise)
        self.assertEqual(r1.overall_status, "INVALID")
        self.assertTrue(len(r1.alerts) > 0)

        # Single good frame does not clear alert immediately (stability_frames=2)
        r2 = svc.evaluate("elbow_flexion", good_lms, side="right", stream_key="k1")
        self.assertFalse(r2.can_start_exercise)

        # Second consecutive good frame clears alert and allows exercise start
        r3 = svc.evaluate("elbow_flexion", good_lms, side="right", stream_key="k1")
        self.assertTrue(r3.can_start_exercise)
        self.assertEqual(r3.overall_status, "VALID")
        self.assertEqual(r3.alerts, [])


if __name__ == "__main__":
    unittest.main()
