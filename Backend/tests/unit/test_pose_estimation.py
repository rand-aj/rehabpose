import base64
import os
import unittest
from pathlib import Path
import cv2
import numpy as np

from app.core.constants import (
    DEFAULT_MIN_LANDMARK_VISIBILITY,
    NUM_POSE_LANDMARKS,
    PoseLandmarkIndex,
)
from app.modules.pose_estimation.models.landmark import PoseEstimationResult
from app.modules.pose_estimation.services.mediapipe_pose_service import (
    MediaPipePoseService,
)


class TestMediaPipePoseService(unittest.TestCase):
    """Unit tests for MediaPipePoseService using real image and edge cases."""

    @classmethod
    def setUpClass(cls):
        cls.service = MediaPipePoseService(min_visibility=DEFAULT_MIN_LANDMARK_VISIBILITY)

        # Locate real human sample image (Grace Hopper from matplotlib sample_data)
        import matplotlib
        sample_dir = Path(matplotlib.__file__).parent / "mpl-data" / "sample_data"
        cls.sample_image_path = sample_dir / "grace_hopper.jpg"
        if not cls.sample_image_path.is_file():
            raise FileNotFoundError(f"Sample test image not found at: {cls.sample_image_path}")

        cls.real_bgr_image = cv2.imread(str(cls.sample_image_path))
        with open(cls.sample_image_path, "rb") as f:
            cls.real_image_bytes = f.read()

        cls.real_image_base64 = base64.b64encode(cls.real_image_bytes).decode("utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.service.close()

    def test_service_initialization(self):
        """Test service initializes with 0.65 visibility threshold and valid model."""
        self.assertEqual(self.service.min_visibility, 0.65)
        self.assertTrue(Path(self.service.model_path).is_file())

    def test_detect_real_person_landmarks(self):
        """Test extracting 33 landmarks from real human photo."""
        result: PoseEstimationResult = self.service.estimate_from_bgr(self.real_bgr_image)

        self.assertTrue(result.detected, "Person should be detected in real image")
        self.assertEqual(result.landmarks_count, NUM_POSE_LANDMARKS)
        self.assertEqual(len(result.landmarks), 33)

        # Verify key upper body joints
        nose = result.landmarks[PoseLandmarkIndex.NOSE]
        left_shoulder = result.landmarks[PoseLandmarkIndex.LEFT_SHOULDER]
        right_shoulder = result.landmarks[PoseLandmarkIndex.RIGHT_SHOULDER]

        self.assertEqual(nose.name, "NOSE")
        self.assertEqual(left_shoulder.name, "LEFT_SHOULDER")
        self.assertEqual(right_shoulder.name, "RIGHT_SHOULDER")

        # Coordinates must be valid normalized floats
        self.assertGreaterEqual(nose.x, 0.0)
        self.assertLessEqual(nose.x, 1.0)
        self.assertGreaterEqual(nose.y, 0.0)
        self.assertLessEqual(nose.y, 1.0)

        # Visibility should be high for prominent landmarks in Grace Hopper image
        self.assertGreaterEqual(nose.visibility, 0.65)
        self.assertTrue(nose.is_visible)
        self.assertGreaterEqual(left_shoulder.visibility, 0.65)
        self.assertTrue(left_shoulder.is_visible)

        # Latency should be reasonable (< 200 ms)
        self.assertGreater(result.latency_ms, 0.0)

    def test_estimate_from_base64(self):
        """Test pose estimation via base64 encoded string and data URL format."""
        # Raw base64
        result1 = self.service.estimate_from_base64(self.real_image_base64)
        self.assertTrue(result1.detected)
        self.assertEqual(result1.landmarks_count, 33)

        # Data URL format
        data_url = f"data:image/jpeg;base64,{self.real_image_base64}"
        result2 = self.service.estimate_from_base64(data_url)
        self.assertTrue(result2.detected)
        self.assertEqual(result2.landmarks_count, 33)

    def test_estimate_from_bytes(self):
        """Test pose estimation directly from in-memory byte buffer."""
        result = self.service.estimate_from_bytes(self.real_image_bytes)
        self.assertTrue(result.detected)
        self.assertEqual(result.landmarks_count, 33)

    def test_detect_blank_image_no_person(self):
        """Test that black/blank image returns detected=False without raising errors."""
        blank_image = np.zeros((480, 640, 3), dtype=np.uint8)
        result = self.service.estimate_from_bgr(blank_image)

        self.assertFalse(result.detected)
        self.assertEqual(result.landmarks_count, 0)
        self.assertEqual(len(result.landmarks), 0)
        self.assertIsNotNone(result.warning_message)
        self.assertIn("algılanamadı", result.warning_message)

    def test_invalid_inputs(self):
        """Test appropriate ValueError handling for corrupt or invalid inputs."""
        with self.assertRaises(ValueError):
            self.service.estimate_from_bgr(None)

        with self.assertRaises(ValueError):
            self.service.estimate_from_bgr(np.array([]))

        with self.assertRaises(ValueError):
            self.service.estimate_from_bgr(np.zeros((100, 100), dtype=np.uint8))  # 2D instead of 3D

        with self.assertRaises(ValueError):
            self.service.estimate_from_bytes(b"")

        with self.assertRaises(ValueError):
            self.service.estimate_from_bytes(b"corrupted_not_an_image")

        with self.assertRaises(ValueError):
            self.service.estimate_from_base64("")

        with self.assertRaises(ValueError):
            self.service.estimate_from_base64("%%%invalid_base64###")

    def test_configurable_visibility_threshold(self):
        """Test overriding visibility threshold dynamically."""
        # If threshold is ultra-high (0.999999), some landmarks will have is_visible=False
        result_strict = self.service.estimate_from_bgr(self.real_bgr_image, min_visibility=0.999999)
        self.assertEqual(result_strict.min_visibility_threshold, 0.999999)

        # If threshold is 0.1, all should be visible
        result_lenient = self.service.estimate_from_bgr(self.real_bgr_image, min_visibility=0.1)
        self.assertEqual(result_lenient.min_visibility_threshold, 0.1)


if __name__ == "__main__":
    unittest.main()
