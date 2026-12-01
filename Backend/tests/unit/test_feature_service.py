import unittest

from app.core.constants import PoseLandmarkIndex
from app.modules.feature_extraction.models.movement_features import (
    BodySide,
    ExerciseType,
)
from app.modules.feature_extraction.services.feature_service import (
    FeatureService,
    TrajectoryTracker,
)
from app.modules.pose_estimation.models.landmark import LandmarkPoint


def _make_dummy_landmark(idx: int, x: float, y: float, visibility: float = 0.9) -> LandmarkPoint:
    return LandmarkPoint(
        id=idx,
        name=f"POINT_{idx}",
        x=x,
        y=y,
        z=0.0,
        visibility=visibility,
        presence=1.0,
        is_visible=visibility >= 0.65,
    )


def _make_33_landmarks_dict(coords: dict[int, tuple[float, float, float]]) -> list[LandmarkPoint]:
    landmarks = []
    for i in range(33):
        if i in coords:
            x, y, vis = coords[i]
            landmarks.append(_make_dummy_landmark(i, x, y, vis))
        else:
            landmarks.append(_make_dummy_landmark(i, 0.5, 0.5, 0.9))
    return landmarks


class TestFeatureService(unittest.TestCase):
    """Unit tests for FeatureService: ROM, angular velocity, and trajectory metrics."""

    def setUp(self):
        self.service = FeatureService(default_min_visibility=0.65)

    # ========================================================================
    # 1. ROM Calculation
    # ========================================================================

    def test_calculate_rom_success(self):
        """Test valid Range of Motion calculation."""
        rom = self.service.calculate_rom(min_angle=25.0, max_angle=135.5)
        self.assertEqual(rom, 110.5)

        # Zero ROM (static posture)
        rom_zero = self.service.calculate_rom(min_angle=90.0, max_angle=90.0)
        self.assertEqual(rom_zero, 0.0)

    def test_calculate_rom_errors(self):
        """Test error handling when max_angle < min_angle or values are NaN."""
        with self.assertRaises(ValueError) as ctx:
            self.service.calculate_rom(min_angle=100.0, max_angle=50.0)
        self.assertIn("cannot be strictly less than", str(ctx.exception))

        with self.assertRaises(ValueError):
            self.service.calculate_rom(min_angle=float("nan"), max_angle=100.0)

    # ========================================================================
    # 2. Angular Velocity Calculation (|Δθ| / Δt)
    # ========================================================================

    def test_calculate_angular_velocity_success(self):
        """Test valid angular velocity in degrees per second."""
        # 30° change over 0.5 seconds = 60°/s
        vel = self.service.calculate_angular_velocity(
            current_angle=40.0,
            previous_angle=10.0,
            current_timestamp=1.5,
            previous_timestamp=1.0,
        )
        self.assertEqual(vel, 60.0)

        # Movement in decreasing direction (e.g. extension from 90° to 45° in 0.25s) -> 180°/s
        vel_descending = self.service.calculate_angular_velocity(
            current_angle=45.0,
            previous_angle=90.0,
            current_timestamp=2.25,
            previous_timestamp=2.0,
        )
        self.assertEqual(vel_descending, 180.0)

    def test_calculate_angular_velocity_invalid_delta_time(self):
        """Test ValueError when time difference is zero or negative."""
        # Same timestamp (Δt = 0)
        with self.assertRaises(ValueError) as ctx1:
            self.service.calculate_angular_velocity(
                current_angle=45.0,
                previous_angle=30.0,
                current_timestamp=1.0,
                previous_timestamp=1.0,
            )
        self.assertIn("Invalid non-positive time delta", str(ctx1.exception))

        # Backward timestamp (Δt < 0)
        with self.assertRaises(ValueError) as ctx2:
            self.service.calculate_angular_velocity(
                current_angle=45.0,
                previous_angle=30.0,
                current_timestamp=1.0,
                previous_timestamp=2.0,
            )
        self.assertIn("Invalid non-positive time delta", str(ctx2.exception))

    # ========================================================================
    # 3. Frame Kinematic Features & Early Elbow Flexion
    # ========================================================================

    def test_extract_frame_features_shoulder_early_elbow_flexion(self):
        """Verifies that early elbow flexion during shoulder flexion is flagged as compensation."""
        landmarks = _make_33_landmarks_dict({
            # Right shoulder flexed to 90° (arm horizontal)
            PoseLandmarkIndex.RIGHT_HIP: (0.5, 0.8, 0.95),
            PoseLandmarkIndex.RIGHT_SHOULDER: (0.5, 0.4, 0.95),
            PoseLandmarkIndex.RIGHT_ELBOW: (0.8, 0.4, 0.95),
            # Forearm flexed up (wrist at (0.8, 0.1)) -> Elbow internal angle 90° -> Flexion 90° (> 25°)
            PoseLandmarkIndex.RIGHT_WRIST: (0.8, 0.1, 0.95),
            # Upright trunk
            PoseLandmarkIndex.LEFT_SHOULDER: (0.3, 0.4, 0.95),
            PoseLandmarkIndex.LEFT_HIP: (0.3, 0.8, 0.95),
        })

        features = self.service.extract_frame_features(
            landmarks=landmarks,
            exercise_type=ExerciseType.SHOULDER_FLEXION,
            side=BodySide.RIGHT,
        )

        self.assertEqual(features.primary_joint_angle.joint_name, "shoulder")
        self.assertAlmostEqual(features.primary_joint_angle.flexion_angle, 90.0, places=1)
        self.assertTrue(features.compensations.is_elbow_early_flexing)
        self.assertGreater(features.compensations.elbow_early_flexion_deg, 25.0)
        self.assertTrue(any("Erken dirsek bükülmesi" in c for c in features.compensations.detected_compensations))

    # ========================================================================
    # 4. TrajectoryTracker
    # ========================================================================

    def test_trajectory_tracker_metrics(self):
        """Test multi-frame accumulation, velocity tracking, and ROM calculation."""
        tracker = TrajectoryTracker(exercise_type=ExerciseType.ELBOW_FLEXION, side=BodySide.RIGHT)

        # Frame 1: 0° at t = 0.0s
        tracker.add_frame(flexion_angle=0.0, timestamp=0.0)
        # Frame 2: 45° at t = 0.5s -> v = 90°/s
        v2 = tracker.add_frame(flexion_angle=45.0, timestamp=0.5)
        self.assertEqual(v2, 90.0)
        # Frame 3: 135° at t = 1.5s -> v = 90°/s
        v3 = tracker.add_frame(flexion_angle=135.0, timestamp=1.5)
        self.assertEqual(v3, 90.0)

        metrics = tracker.compute_metrics()
        self.assertEqual(metrics.min_flexion_angle, 0.0)
        self.assertEqual(metrics.max_flexion_angle, 135.0)
        self.assertEqual(metrics.range_of_motion, 135.0)
        self.assertEqual(metrics.duration_seconds, 1.5)
        self.assertEqual(metrics.peak_angular_velocity, 90.0)
        self.assertEqual(metrics.sample_count, 3)
        self.assertTrue(metrics.is_rom_reliable)


if __name__ == "__main__":
    unittest.main()
