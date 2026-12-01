import math
import unittest
from pathlib import Path
import cv2
import matplotlib

from app.core.constants import PoseLandmarkIndex
from app.modules.feature_extraction.models.movement_features import BodySide
from app.modules.feature_extraction.services.angle_calculator import (
    calculate_2d_vector_angle,
    calculate_elbow_angle,
    calculate_shoulder_angle,
    calculate_shoulder_elevation,
    calculate_trunk_tilt,
)
from app.modules.pose_estimation.models.landmark import LandmarkPoint
from app.modules.pose_estimation.services.mediapipe_pose_service import (
    MediaPipePoseService,
)


def _make_dummy_landmark(idx: int, x: float, y: float, visibility: float = 0.9) -> LandmarkPoint:
    """Helper to construct dummy landmark points for geometric testing."""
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
    """Generates 33 landmarks, overriding specific indices with (x, y, visibility)."""
    landmarks = []
    for i in range(33):
        if i in coords:
            x, y, vis = coords[i]
            landmarks.append(_make_dummy_landmark(i, x, y, vis))
        else:
            landmarks.append(_make_dummy_landmark(i, 0.5, 0.5, 0.9))
    return landmarks


class TestAngleCalculator(unittest.TestCase):
    """Unit tests for 2D angle calculations, known geometric angles, aspect ratio, and biomechanics."""

    # ========================================================================
    # 1. Known Geometric Angles: 0°, 45°, 90°, 180°
    # ========================================================================

    def test_known_angle_0_degrees(self):
        """Test collinear vectors pointing in the exact same direction (0°)."""
        vertex = (0.0, 0.0)
        p1 = (1.0, 0.0)
        p2 = (2.0, 0.0)
        angle = calculate_2d_vector_angle(p1, vertex, p2, aspect_ratio=1.0)
        self.assertAlmostEqual(angle, 0.0, places=2)

    def test_known_angle_45_degrees(self):
        """Test 45° angle between (1, 0) and (1, 1) from vertex (0, 0)."""
        vertex = (0.0, 0.0)
        p1 = (1.0, 0.0)
        p2 = (1.0, 1.0)
        angle = calculate_2d_vector_angle(p1, vertex, p2, aspect_ratio=1.0)
        self.assertAlmostEqual(angle, 45.0, places=2)

    def test_known_angle_90_degrees(self):
        """Test orthogonal 90° right angle between (1, 0) and (0, 1) from vertex (0, 0)."""
        vertex = (0.0, 0.0)
        p1 = (1.0, 0.0)
        p2 = (0.0, 1.0)
        angle = calculate_2d_vector_angle(p1, vertex, p2, aspect_ratio=1.0)
        self.assertAlmostEqual(angle, 90.0, places=2)

    def test_known_angle_180_degrees(self):
        """Test collinear opposite vectors (180°) between (1, 0) and (-1, 0) from vertex (0, 0)."""
        vertex = (0.0, 0.0)
        p1 = (1.0, 0.0)
        p2 = (-1.0, 0.0)
        angle = calculate_2d_vector_angle(p1, vertex, p2, aspect_ratio=1.0)
        self.assertAlmostEqual(angle, 180.0, places=2)

    # ========================================================================
    # 2. Aspect Ratio Compensation
    # ========================================================================

    def test_aspect_ratio_correction(self):
        """Verifies horizontal scaling corrects angle distortion for non-square frames."""
        vertex = (0.0, 0.0)
        p1 = (1.0, 0.0)
        p2 = (1.0, 1.0)

        # In square aspect ratio (1.0), angle is 45°
        angle_1 = calculate_2d_vector_angle(p1, vertex, p2, aspect_ratio=1.0)
        self.assertEqual(angle_1, 45.0)

        # When aspect ratio is 2.0 (image is twice as wide as tall),
        # Vector v = (1*2, 1) = (2, 1). Angle with (2, 0) = atan(1/2) ≈ 26.57°
        angle_2 = calculate_2d_vector_angle(p1, vertex, p2, aspect_ratio=2.0)
        self.assertAlmostEqual(angle_2, 26.57, places=1)

    # ========================================================================
    # 3. Error Handling: Zero-length vectors, Non-finite, Missing landmarks
    # ========================================================================

    def test_zero_length_vector_error(self):
        """Test ValueError when landmarks are coincident/identical (zero vector)."""
        vertex = (0.5, 0.5)
        coincident_pt = (0.5, 0.5)
        valid_pt = (0.8, 0.5)

        with self.assertRaises(ValueError) as ctx:
            calculate_2d_vector_angle(coincident_pt, vertex, valid_pt)
        self.assertIn("Zero-length vector", str(ctx.exception))

    def test_non_finite_coordinates_error(self):
        """Test ValueError on NaN or infinite coordinates."""
        with self.assertRaises(ValueError):
            calculate_2d_vector_angle((float("nan"), 0.0), (0.0, 0.0), (1.0, 0.0))

        with self.assertRaises(ValueError):
            calculate_2d_vector_angle((1.0, 0.0), (0.0, 0.0), (1.0, 0.0), aspect_ratio=-1.0)

    def test_missing_landmark_index_error(self):
        """Test ValueError when landmark list is shorter than required index."""
        incomplete_landmarks = [_make_dummy_landmark(0, 0.0, 0.0)]
        with self.assertRaises(ValueError) as ctx:
            calculate_elbow_angle(incomplete_landmarks, side=BodySide.RIGHT)
        self.assertIn("Missing required landmark", str(ctx.exception))

    # ========================================================================
    # 4. Internal Angle vs. Clinical Flexion Angle
    # ========================================================================

    def test_elbow_internal_vs_flexion_angle(self):
        """Verifies clinical distinction:
        - Full extension: internal ≈ 180°, flexion = 0°
        - 90° bent: internal = 90°, flexion = 90°
        - 40° acute bend: internal = 40°, flexion = 140°
        """
        # Fully extended arm pointing straight down
        shoulder = (0.5, 0.2, 0.9)
        elbow = (0.5, 0.5, 0.9)
        wrist = (0.5, 0.8, 0.9)

        landmarks_extended = _make_33_landmarks_dict({
            PoseLandmarkIndex.RIGHT_SHOULDER: shoulder,
            PoseLandmarkIndex.RIGHT_ELBOW: elbow,
            PoseLandmarkIndex.RIGHT_WRIST: wrist,
        })
        res_extended = calculate_elbow_angle(landmarks_extended, side=BodySide.RIGHT)
        self.assertAlmostEqual(res_extended.internal_angle, 180.0, places=1)
        self.assertAlmostEqual(res_extended.flexion_angle, 0.0, places=1)

        # 90° bent elbow
        wrist_90 = (0.8, 0.5, 0.9)  # Forearm horizontal
        landmarks_90 = _make_33_landmarks_dict({
            PoseLandmarkIndex.RIGHT_SHOULDER: shoulder,
            PoseLandmarkIndex.RIGHT_ELBOW: elbow,
            PoseLandmarkIndex.RIGHT_WRIST: wrist_90,
        })
        res_90 = calculate_elbow_angle(landmarks_90, side=BodySide.RIGHT)
        self.assertAlmostEqual(res_90.internal_angle, 90.0, places=1)
        self.assertAlmostEqual(res_90.flexion_angle, 90.0, places=1)

    # ========================================================================
    # 5. Right vs. Left Side Calculations
    # ========================================================================

    def test_left_and_right_side_elbow_and_shoulder(self):
        """Verifies separate calculations for left vs right limbs."""
        landmarks = _make_33_landmarks_dict({
            # Left arm: 90° bend
            PoseLandmarkIndex.LEFT_SHOULDER: (0.3, 0.2, 0.95),
            PoseLandmarkIndex.LEFT_ELBOW: (0.3, 0.5, 0.95),
            PoseLandmarkIndex.LEFT_WRIST: (0.1, 0.5, 0.95),
            PoseLandmarkIndex.LEFT_HIP: (0.3, 0.8, 0.95),
            # Right arm: fully extended (180°)
            PoseLandmarkIndex.RIGHT_SHOULDER: (0.7, 0.2, 0.95),
            PoseLandmarkIndex.RIGHT_ELBOW: (0.7, 0.5, 0.95),
            PoseLandmarkIndex.RIGHT_WRIST: (0.7, 0.8, 0.95),
            PoseLandmarkIndex.RIGHT_HIP: (0.7, 0.8, 0.95),
        })

        left_elbow = calculate_elbow_angle(landmarks, side=BodySide.LEFT)
        right_elbow = calculate_elbow_angle(landmarks, side=BodySide.RIGHT)

        self.assertAlmostEqual(left_elbow.internal_angle, 90.0, places=1)
        self.assertAlmostEqual(left_elbow.flexion_angle, 90.0, places=1)
        self.assertAlmostEqual(right_elbow.internal_angle, 180.0, places=1)
        self.assertAlmostEqual(right_elbow.flexion_angle, 0.0, places=1)

        left_shoulder = calculate_shoulder_angle(landmarks, side=BodySide.LEFT)
        right_shoulder = calculate_shoulder_angle(landmarks, side=BodySide.RIGHT)

        # Arms hanging down along hip-shoulder line -> flexion angle 0°
        self.assertAlmostEqual(left_shoulder.flexion_angle, 0.0, places=1)
        self.assertAlmostEqual(right_shoulder.flexion_angle, 0.0, places=1)

    # ========================================================================
    # 6. Visibility Threshold Guardrail (< 0.65)
    # ========================================================================

    def test_low_visibility_warning(self):
        """Verifies that landmarks with visibility < 0.65 return is_reliable=False with warning."""
        landmarks_low_vis = _make_33_landmarks_dict({
            PoseLandmarkIndex.RIGHT_SHOULDER: (0.5, 0.2, 0.9),
            PoseLandmarkIndex.RIGHT_ELBOW: (0.5, 0.5, 0.55),  # 0.55 < 0.65
            PoseLandmarkIndex.RIGHT_WRIST: (0.5, 0.8, 0.9),
        })
        result = calculate_elbow_angle(landmarks_low_vis, side=BodySide.RIGHT)

        self.assertFalse(result.is_reliable)
        self.assertEqual(result.min_visibility, 0.55)
        self.assertIsNotNone(result.warning_message)
        self.assertIn("Düşük görünürlük uyarısı", result.warning_message)

    # ========================================================================
    # 7. Real MediaPipe Landmarks Validation (Grace Hopper Image)
    # ========================================================================

    def test_real_mediapipe_landmarks_angles(self):
        """Extracts real landmarks via MediaPipePoseService and computes actual angles."""
        import matplotlib
        sample_path = Path(matplotlib.__file__).parent / "mpl-data" / "sample_data" / "grace_hopper.jpg"
        bgr = cv2.imread(str(sample_path))
        h, w, _ = bgr.shape
        aspect_ratio = w / h

        with MediaPipePoseService() as pose_service:
            detection = pose_service.estimate_from_bgr(bgr)

        self.assertTrue(detection.detected)
        self.assertEqual(len(detection.landmarks), 33)

        # Compute right & left elbow angles on real image
        right_elbow = calculate_elbow_angle(detection.landmarks, side=BodySide.RIGHT, aspect_ratio=aspect_ratio)
        left_elbow = calculate_elbow_angle(detection.landmarks, side=BodySide.LEFT, aspect_ratio=aspect_ratio)

        # Angles must be valid numbers within [0.0, 180.0]
        self.assertTrue(0.0 <= right_elbow.internal_angle <= 180.0)
        self.assertTrue(0.0 <= right_elbow.flexion_angle <= 180.0)
        self.assertTrue(0.0 <= left_elbow.internal_angle <= 180.0)
        self.assertTrue(0.0 <= left_elbow.flexion_angle <= 180.0)

    # ========================================================================
    # 8. Compensatory Features (Trunk Tilt & Shoulder Elevation)
    # ========================================================================

    def test_trunk_tilt_and_shoulder_elevation(self):
        """Verifies neutral vs compensating posture metrics."""
        # Perfectly upright neutral posture
        neutral_landmarks = _make_33_landmarks_dict({
            PoseLandmarkIndex.LEFT_SHOULDER: (0.4, 0.2, 0.9),
            PoseLandmarkIndex.RIGHT_SHOULDER: (0.6, 0.2, 0.9),
            PoseLandmarkIndex.LEFT_HIP: (0.4, 0.6, 0.9),
            PoseLandmarkIndex.RIGHT_HIP: (0.6, 0.6, 0.9),
        })

        tilt, is_tilt, _, _ = calculate_trunk_tilt(neutral_landmarks)
        elev, is_elev, _, _ = calculate_shoulder_elevation(neutral_landmarks)

        self.assertAlmostEqual(tilt, 0.0, places=1)
        self.assertFalse(is_tilt)
        self.assertAlmostEqual(elev, 0.0, places=1)
        self.assertFalse(is_elev)

        # Leaning trunk posture (lateral tilt)
        leaning_landmarks = _make_33_landmarks_dict({
            PoseLandmarkIndex.LEFT_SHOULDER: (0.5, 0.2, 0.9),  # Shifted right by 0.1
            PoseLandmarkIndex.RIGHT_SHOULDER: (0.7, 0.2, 0.9),
            PoseLandmarkIndex.LEFT_HIP: (0.4, 0.6, 0.9),
            PoseLandmarkIndex.RIGHT_HIP: (0.6, 0.6, 0.9),
        })
        tilt_leaning, is_tilt_leaning, _, _ = calculate_trunk_tilt(leaning_landmarks)
        self.assertGreater(tilt_leaning, 10.0)
        self.assertTrue(is_tilt_leaning)


if __name__ == "__main__":
    unittest.main()
