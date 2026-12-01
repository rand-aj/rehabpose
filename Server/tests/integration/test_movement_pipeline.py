import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.core.constants import LANDMARK_INDICES
from app.modules.calibration.services.calibration_service import CalibrationService
from app.modules.pose_estimation.models.landmark import Landmark2D
from app.modules.pose_estimation.services.mediapipe_pose_service import MediaPipePoseService
from app.modules.results.services.results_service import ResultsService
from app.modules.sessions.models.session import CreateSessionRequest
from app.modules.sessions.services.session_service import SessionService


def _make_elbow_landmarks(
    wrist_x: float, wrist_y: float, visibility: float = 0.95
) -> list[Landmark2D]:
    return [
        Landmark2D(index=LANDMARK_INDICES["left_shoulder"], x=0.35, y=0.3, z=0.0, visibility=visibility),
        Landmark2D(index=LANDMARK_INDICES["right_shoulder"], x=0.55, y=0.3, z=0.0, visibility=visibility),
        Landmark2D(index=LANDMARK_INDICES["right_elbow"], x=0.55, y=0.5, z=0.0, visibility=visibility),
        Landmark2D(index=LANDMARK_INDICES["right_wrist"], x=wrist_x, y=wrist_y, z=0.0, visibility=visibility),
        Landmark2D(index=LANDMARK_INDICES["left_hip"], x=0.35, y=0.7, z=0.0, visibility=visibility),
        Landmark2D(index=LANDMARK_INDICES["right_hip"], x=0.55, y=0.7, z=0.0, visibility=visibility),
    ]


class TestMovementPipeline(unittest.TestCase):
    def setUp(self):
        self.sessions = SessionService(
            pose_service=MediaPipePoseService(),
            calibration_service=CalibrationService(),
        )
        self.results = ResultsService()

    def test_calibration_and_feature_extraction_session(self):
        session = self.sessions.create_session(
            CreateSessionRequest(exercise_id="elbow_flexion")
        )
        ts = 0.0
        for _ in range(SessionService.CALIBRATION_FRAMES_REQUIRED):
            res = self.sessions.process_landmarks_direct(
                session.session_id, _make_elbow_landmarks(0.55, 0.7), timestamp_ms=ts
            )
            ts += 50.0

        self.assertTrue(res["calibrated"])

        active = self.sessions.process_landmarks_direct(
            session.session_id, _make_elbow_landmarks(0.75, 0.5), timestamp_ms=ts
        )
        self.assertEqual(active["status"], "active")
        self.assertIn("features", active)
        self.assertAlmostEqual(active["features"]["joint_angle_deg"], 90.0, delta=65.0)

        closed = self.sessions.end_session(session.session_id)
        tracker = self.sessions.get_tracker(session.session_id)
        summary = self.results.aggregate_session(
            closed, tracker.completed_repetitions if tracker else []
        )
        self.assertEqual(summary.session_id, session.session_id)

    def test_auto_switches_to_left_arm_when_both_visible_and_left_moves(self):
        session = self.sessions.create_session(
            CreateSessionRequest(exercise_id="elbow_flexion")
        )

        def both_arms(left_wx: float, left_wy: float) -> list[Landmark2D]:
            return [
                Landmark2D(index=LANDMARK_INDICES["left_shoulder"], x=0.35, y=0.3, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["left_elbow"], x=0.35, y=0.5, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["left_wrist"], x=left_wx, y=left_wy, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["left_hip"], x=0.35, y=0.7, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["right_shoulder"], x=0.55, y=0.3, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["right_elbow"], x=0.55, y=0.5, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["right_wrist"], x=0.55, y=0.7, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["right_hip"], x=0.55, y=0.7, z=0.0, visibility=0.95),
            ]

        ts = 0.0
        for _ in range(SessionService.CALIBRATION_FRAMES_REQUIRED):
            self.sessions.process_landmarks_direct(
                session.session_id, both_arms(0.35, 0.7), timestamp_ms=ts
            )
            ts += 50.0

        # Now user flexes the LEFT arm while right arm stays still
        res = self.sessions.process_landmarks_direct(
            session.session_id, both_arms(0.15, 0.5), timestamp_ms=ts
        )
        self.assertEqual(res["detected_side"], "left")

    def test_counts_both_right_and_left_arms_freely(self):
        session = self.sessions.create_session(
            CreateSessionRequest(exercise_id="elbow_flexion")
        )

        def pose(r_wx, r_wy, l_wx, l_wy):
            return [
                Landmark2D(index=LANDMARK_INDICES["left_shoulder"], x=0.35, y=0.3, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["left_elbow"], x=0.35, y=0.5, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["left_wrist"], x=l_wx, y=l_wy, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["left_hip"], x=0.35, y=0.7, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["right_shoulder"], x=0.55, y=0.3, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["right_elbow"], x=0.55, y=0.5, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["right_wrist"], x=r_wx, y=r_wy, z=0.0, visibility=0.95),
                Landmark2D(index=LANDMARK_INDICES["right_hip"], x=0.55, y=0.7, z=0.0, visibility=0.95),
            ]

        ts = 0.0
        for _ in range(SessionService.CALIBRATION_FRAMES_REQUIRED):
            self.sessions.process_landmarks_direct(
                session.session_id, pose(0.55, 0.7, 0.35, 0.7), timestamp_ms=ts
            )
            ts += 50.0

        # 1 rep with RIGHT arm — enough peak & return frames to overcome EMA smoothing
        for r_wx, r_wy in [
            (0.75, 0.5),  # 90 deg — moving
            (0.65, 0.35), # ~34 deg — peak
            (0.65, 0.35), # ~34 deg — hold at peak
            (0.65, 0.35), # ~34 deg — hold at peak
            (0.75, 0.5),  # 90 deg — returning
            (0.55, 0.7),  # 180 deg — returning
            (0.55, 0.7),  # 180 deg — returning
            (0.55, 0.7),  # 180 deg — returning
            (0.55, 0.7),  # 180 deg — should complete
        ]:
            ts += 250.0
            res = self.sessions.process_landmarks_direct(
                session.session_id, pose(r_wx, r_wy, 0.35, 0.7), timestamp_ms=ts
            )
        self.assertEqual(res["features"]["repetition_count"], 1)

        # Now user freely switches and does 1 rep with LEFT arm
        for l_wx, l_wy in [
            (0.15, 0.5),  # 90 deg — moving
            (0.25, 0.35), # peak flexion
            (0.25, 0.35), # hold at peak
            (0.25, 0.35), # hold at peak
            (0.15, 0.5),  # returning
            (0.35, 0.7),  # returning
            (0.35, 0.7),  # returning
            (0.35, 0.7),  # returning
            (0.35, 0.7),  # should complete
        ]:
            ts += 250.0
            res = self.sessions.process_landmarks_direct(
                session.session_id, pose(0.55, 0.7, l_wx, l_wy), timestamp_ms=ts
            )
        self.assertEqual(res["features"]["repetition_count"], 2)


if __name__ == "__main__":
    unittest.main()
