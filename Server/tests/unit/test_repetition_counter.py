import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.core.constants import LANDMARK_INDICES
from app.modules.calibration.models.calibration_data import BaselineCalibration
from app.modules.feature_extraction.services.feature_service import SessionFeatureTracker
from app.modules.pose_estimation.models.landmark import Landmark2D


def _make_landmarks(
    right_elbow_pos=(0.55, 0.5),
    right_wrist_pos=(0.55, 0.7),
) -> list[Landmark2D]:
    return [
        Landmark2D(index=LANDMARK_INDICES["left_shoulder"], x=0.35, y=0.3, z=0.0, visibility=0.95),
        Landmark2D(index=LANDMARK_INDICES["right_shoulder"], x=0.55, y=0.3, z=0.0, visibility=0.95),
        Landmark2D(
            index=LANDMARK_INDICES["right_elbow"],
            x=right_elbow_pos[0],
            y=right_elbow_pos[1],
            z=0.0,
            visibility=0.95,
        ),
        Landmark2D(
            index=LANDMARK_INDICES["right_wrist"],
            x=right_wrist_pos[0],
            y=right_wrist_pos[1],
            z=0.0,
            visibility=0.95,
        ),
        Landmark2D(index=LANDMARK_INDICES["left_hip"], x=0.35, y=0.7, z=0.0, visibility=0.95),
        Landmark2D(index=LANDMARK_INDICES["right_hip"], x=0.55, y=0.7, z=0.0, visibility=0.95),
    ]


class TestSessionFeatureTracker(unittest.TestCase):
    def _elbow_tracker(self) -> SessionFeatureTracker:
        baseline = BaselineCalibration(
            session_id="test-session",
            exercise_id="elbow_flexion",
            side="right",
            baseline_joint_angle_deg=180.0,
            baseline_secondary_angle_deg=0.0,
            baseline_trunk_lean_sideways_deg=0.0,
            baseline_trunk_lean_depth_deg=0.0,
            baseline_shoulder_elevation_ratio=0.0,
            frames_used=8,
        )
        return SessionFeatureTracker(
            exercise_id="elbow_flexion",
            side="right",
            baseline=baseline,
            angle_alpha=1.0,
        )

    def _shoulder_tracker(self) -> SessionFeatureTracker:
        baseline = BaselineCalibration(
            session_id="test-session",
            exercise_id="shoulder_flexion",
            side="right",
            baseline_joint_angle_deg=0.0,
            baseline_secondary_angle_deg=180.0,
            baseline_trunk_lean_sideways_deg=0.0,
            baseline_trunk_lean_depth_deg=0.0,
            baseline_shoulder_elevation_ratio=0.0,
            frames_used=8,
        )
        return SessionFeatureTracker(
            exercise_id="shoulder_flexion",
            side="right",
            baseline=baseline,
            angle_alpha=1.0,
        )

    def test_completed_elbow_repetition_and_rom(self):
        tracker = self._elbow_tracker()
        sequence = [
            (0.0, (0.55, 0.5), (0.55, 0.7)),    # 180 deg (start)
            (400.0, (0.55, 0.5), (0.75, 0.5)),  # 90 deg (moving -> target)
            (900.0, (0.55, 0.5), (0.65, 0.35)), # ~37 deg (peak flexion)
            (1300.0, (0.55, 0.5), (0.75, 0.5)), # 90 deg (returning)
            (1800.0, (0.55, 0.5), (0.55, 0.7)), # 180 deg (completed)
        ]
        results = [
            tracker.update(_make_landmarks(ep, wp), ts)
            for ts, ep, wp in sequence
        ]
        self.assertEqual(results[-1].repetition_count, 1)
        self.assertIsNotNone(results[-1].completed_repetition)
        self.assertGreater(results[-1].rom_deg, 100.0)
        self.assertGreater(results[-1].last_completed_duration_s, 0.0)

    def test_elbow_rejects_excessive_shoulder_raise(self):
        tracker = self._elbow_tracker()
        # User raises whole arm forward (shoulder angle rises > 90 deg) while bending elbow
        sequence = [
            (0.0, (0.55, 0.5), (0.55, 0.7)),    # start
            (400.0, (0.75, 0.3), (0.75, 0.1)),  # shoulder raised to 90 deg + elbow bent 90 deg
            (900.0, (0.75, 0.25), (0.65, 0.1)), # shoulder > 90 deg
            (1400.0, (0.55, 0.5), (0.55, 0.7)), # back to start
        ]
        results = [
            tracker.update(_make_landmarks(ep, wp), ts)
            for ts, ep, wp in sequence
        ]
        self.assertEqual(results[-1].repetition_count, 1)
        self.assertIsNotNone(results[-1].completed_repetition)
        self.assertEqual(results[-1].completed_repetition.classification, "Incorrect")
        self.assertFalse(results[1].exercise_match)

    def test_completed_shoulder_repetition_with_straight_arm(self):
        tracker = self._shoulder_tracker()
        sequence = [
            (0.0, (0.55, 0.5), (0.55, 0.7)),    # 0 deg shoulder, 180 deg elbow
            (400.0, (0.75, 0.3), (0.95, 0.3)),  # 90 deg shoulder, 180 deg elbow
            (900.0, (0.70, 0.15), (0.85, 0.0)), # ~140 deg shoulder, 180 deg elbow
            (1300.0, (0.75, 0.3), (0.95, 0.3)), # returning
            (1800.0, (0.55, 0.5), (0.55, 0.7)), # back to start
        ]
        results = [
            tracker.update(_make_landmarks(ep, wp), ts)
            for ts, ep, wp in sequence
        ]
        self.assertEqual(results[-1].repetition_count, 1)
        self.assertTrue(results[-1].exercise_match)

    def test_shoulder_rejects_bent_elbow(self):
        tracker = self._shoulder_tracker()
        # User raises shoulder while bending elbow to 90 deg (invalid shoulder flexion)
        sequence = [
            (0.0, (0.55, 0.5), (0.55, 0.7)),    # start
            (400.0, (0.75, 0.3), (0.75, 0.1)),  # shoulder 90 deg, elbow 90 deg (< 130)
            (900.0, (0.70, 0.15), (0.55, 0.15)),# elbow severely bent
            (1400.0, (0.55, 0.5), (0.55, 0.7)), # back to start
        ]
        results = [
            tracker.update(_make_landmarks(ep, wp), ts)
            for ts, ep, wp in sequence
        ]
        self.assertEqual(results[-1].repetition_count, 1)
        self.assertIsNotNone(results[-1].completed_repetition)
        self.assertEqual(results[-1].completed_repetition.classification, "Incorrect")
        self.assertFalse(results[1].exercise_match)

    def test_rejects_too_fast_jitter_movement(self):
        tracker = self._elbow_tracker()
        sequence = [
            (0.0, (0.55, 0.5), (0.55, 0.7)),
            (100.0, (0.55, 0.5), (0.75, 0.5)),
            (200.0, (0.55, 0.5), (0.55, 0.7)),  # total duration 0.2s < 0.5s
        ]
        results = [
            tracker.update(_make_landmarks(ep, wp), ts)
            for ts, ep, wp in sequence
        ]
        self.assertEqual(results[-1].repetition_count, 0)

    def test_signed_angular_velocity_and_tracking_loss_duration(self):
        tracker = self._elbow_tracker()
        r0 = tracker.update(_make_landmarks((0.55, 0.5), (0.55, 0.7)), 0.0)
        self.assertEqual(r0.angular_velocity_deg_s, 0.0)

        # Flexing from 180 -> 90 in 0.5s: negative signed velocity
        r1 = tracker.update(_make_landmarks((0.55, 0.5), (0.75, 0.5)), 500.0)
        self.assertLess(r1.angular_velocity_deg_s, 0.0)
        self.assertGreater(r1.angular_speed_deg_s, 0.0)

        # Reach peak ~34 deg at 1000ms
        tracker.update(_make_landmarks((0.55, 0.5), (0.65, 0.35)), 1000.0)

        # Tracking lost for 5 seconds (1200ms -> 6200ms)
        tracker.pause_on_tracking_loss(1200.0)

        # Resume extending back to 90 -> 180: positive signed velocity
        r_ext = tracker.update(_make_landmarks((0.55, 0.5), (0.75, 0.5)), 6200.0)
        r_done = tracker.update(_make_landmarks((0.55, 0.5), (0.55, 0.7)), 6700.0)
        self.assertGreater(r_done.angular_velocity_deg_s, 0.0)
        self.assertEqual(r_done.repetition_count, 1)
        # Duration should exclude the 5.0s tracking loss (~1.7s, not ~6.7s)
        self.assertLess(r_done.completed_repetition.duration_s, 3.0)


if __name__ == "__main__":
    unittest.main()
