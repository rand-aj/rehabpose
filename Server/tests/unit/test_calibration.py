import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.core.constants import LANDMARK_INDICES
from app.modules.calibration.services.calibration_service import CalibrationService
from app.modules.feature_extraction.models.movement_features import CompletedRepetition
from app.modules.pose_estimation.models.landmark import Landmark2D
from app.modules.rule_based_evaluation.services.rule_engine import RuleEngine


def _make_pose(visibility: float = 0.95, trunk_offset_x: float = 0.0) -> list[Landmark2D]:
    return [
        Landmark2D(index=LANDMARK_INDICES["left_shoulder"], x=0.35 + trunk_offset_x, y=0.3, z=0.0, visibility=visibility),
        Landmark2D(index=LANDMARK_INDICES["right_shoulder"], x=0.55 + trunk_offset_x, y=0.3, z=0.0, visibility=visibility),
        Landmark2D(index=LANDMARK_INDICES["right_elbow"], x=0.55 + trunk_offset_x, y=0.5, z=0.0, visibility=visibility),
        Landmark2D(index=LANDMARK_INDICES["right_wrist"], x=0.55 + trunk_offset_x, y=0.7, z=0.0, visibility=visibility),
        Landmark2D(index=LANDMARK_INDICES["left_hip"], x=0.35, y=0.7, z=0.0, visibility=visibility),
        Landmark2D(index=LANDMARK_INDICES["right_hip"], x=0.55, y=0.7, z=0.0, visibility=visibility),
    ]


class TestCalibrationAndRules(unittest.TestCase):
    def test_calibration_rejects_low_visibility_frames(self):
        calib = CalibrationService(required_stable_frames=4)
        for _ in range(4):
            done, count, baseline = calib.add_calibration_sample(
                "s1", "elbow_flexion", "right", _make_pose(visibility=0.40)
            )
        self.assertFalse(done)
        self.assertEqual(count, 0)
        self.assertIsNone(baseline)

    def test_calibration_succeeds_with_upright_visible_frames(self):
        calib = CalibrationService(required_stable_frames=4)
        done = False
        baseline = None
        for _ in range(4):
            done, count, baseline = calib.add_calibration_sample(
                "s2", "elbow_flexion", "right", _make_pose(visibility=0.95)
            )
        self.assertTrue(done)
        self.assertIsNotNone(baseline)
        self.assertTrue(baseline.posture_reliable)
        self.assertAlmostEqual(baseline.baseline_joint_angle_deg, 180.0, places=1)

    def test_rule_engine_fixed_vs_personalized_and_incomplete(self):
        engine = RuleEngine()
        rep = CompletedRepetition(
            rep_number=1,
            duration_s=2.0,
            min_angle_deg=85.0,
            max_angle_deg=175.0,
            rom_deg=90.0,
            compensatory_types=[],
        )
        fixed_res = engine.evaluate_repetition("elbow_flexion", rep)
        self.assertEqual(fixed_res.classification, "Incorrect")
        self.assertEqual(fixed_res.reference_mode, "fixed")

        pers_res = engine.evaluate_repetition(
            "elbow_flexion", rep, personalized_target_rom_deg=85.0
        )
        self.assertEqual(pers_res.classification, "Correct")
        self.assertEqual(pers_res.reference_mode, "personalized")

        inc_res = engine.evaluate_repetition(
            "elbow_flexion", None, aborted_incomplete=True
        )
        self.assertEqual(inc_res.classification, "Incomplete")


if __name__ == "__main__":
    unittest.main()
