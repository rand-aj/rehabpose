import unittest

from app.api.api_router import calculate_kinematic_angles, calculate_velocity_and_rom
from app.core.constants import PoseLandmarkIndex
from app.core.dependencies import get_feature_service
from app.modules.feature_extraction.models.movement_features import (
    AngularVelocityRequest,
    AngularVelocityResult,
    BodySide,
    ExerciseType,
    FeatureExtractionRequest,
    KinematicFrameFeatures,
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


class TestFeaturesAPI(unittest.TestCase):
    """Integration tests for feature extraction API endpoints in api_router.py."""

    @classmethod
    def setUpClass(cls):
        cls.feature_service = get_feature_service()

        # Build 33 landmarks for a 90° right elbow flexion
        cls.valid_landmarks = _make_33_landmarks_dict({
            PoseLandmarkIndex.RIGHT_SHOULDER: (0.5, 0.2, 0.9),
            PoseLandmarkIndex.RIGHT_ELBOW: (0.5, 0.5, 0.9),
            PoseLandmarkIndex.RIGHT_WRIST: (0.8, 0.5, 0.9),
            PoseLandmarkIndex.LEFT_SHOULDER: (0.3, 0.2, 0.9),
            PoseLandmarkIndex.RIGHT_HIP: (0.5, 0.8, 0.9),
            PoseLandmarkIndex.LEFT_HIP: (0.3, 0.8, 0.9),
        })

    def test_calculate_angles_endpoint_success(self):
        """Verifies POST /api/features/calculate-angles returns valid KinematicFrameFeatures."""
        payload = FeatureExtractionRequest(
            landmarks=self.valid_landmarks,
            exercise_type=ExerciseType.ELBOW_FLEXION,
            side=BodySide.RIGHT,
            aspect_ratio=1.0,
            timestamp=100.0,
        )

        response: KinematicFrameFeatures = calculate_kinematic_angles(
            payload=payload,
            feature_service=self.feature_service,
        )

        self.assertEqual(response.exercise_type, ExerciseType.ELBOW_FLEXION)
        self.assertEqual(response.side, BodySide.RIGHT)
        self.assertEqual(response.primary_joint_angle.joint_name, "elbow")
        self.assertAlmostEqual(response.primary_joint_angle.internal_angle, 90.0, places=1)
        self.assertAlmostEqual(response.primary_joint_angle.flexion_angle, 90.0, places=1)
        self.assertTrue(response.primary_joint_angle.is_reliable)

    def test_calculate_angles_aspect_ratio_from_dimensions(self):
        """Verifies aspect ratio is computed automatically from image_width / image_height."""
        payload = FeatureExtractionRequest(
            landmarks=self.valid_landmarks,
            exercise_type=ExerciseType.ELBOW_FLEXION,
            side=BodySide.RIGHT,
            image_width=1920,
            image_height=1080,
        )

        response: KinematicFrameFeatures = calculate_kinematic_angles(
            payload=payload,
            feature_service=self.feature_service,
        )
        self.assertAlmostEqual(response.aspect_ratio_applied, 1920 / 1080, places=3)

    def test_angular_velocity_endpoint_success(self):
        """Verifies POST /api/features/angular-velocity returns velocity and ROM."""
        payload = AngularVelocityRequest(
            current_angle=120.0,
            previous_angle=60.0,
            current_timestamp=2.0,
            previous_timestamp=1.0,
            min_angle_observed=15.0,
            max_angle_observed=125.0,
        )

        response: AngularVelocityResult = calculate_velocity_and_rom(
            payload=payload,
            feature_service=self.feature_service,
        )

        self.assertEqual(response.angular_velocity, 60.0)
        self.assertEqual(response.delta_angle, 60.0)
        self.assertEqual(response.delta_time, 1.0)
        self.assertEqual(response.range_of_motion, 110.0)


if __name__ == "__main__":
    unittest.main()
