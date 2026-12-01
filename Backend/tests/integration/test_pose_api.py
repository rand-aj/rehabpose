import base64
import unittest
from pathlib import Path
import matplotlib
from fastapi import HTTPException

from app.api.api_router import (
    estimate_pose_from_base64,
    health_check,
    pose_service_status,
)
from app.core.dependencies import get_pose_service
from app.modules.pose_estimation.models.landmark import (
    PoseEstimateRequest,
    PoseEstimationResult,
)


class TestPoseEstimationAPI(unittest.TestCase):
    """Integration tests for FastAPI endpoints in api_router.py."""

    @classmethod
    def setUpClass(cls):
        cls.pose_service = get_pose_service()

        # Load sample human photo (Grace Hopper)
        sample_path = (
            Path(matplotlib.__file__).parent
            / "mpl-data"
            / "sample_data"
            / "grace_hopper.jpg"
        )
        with open(sample_path, "rb") as f:
            cls.sample_bytes = f.read()

        cls.sample_base64 = base64.b64encode(cls.sample_bytes).decode("utf-8")

    def test_health_check_endpoint_preserved(self):
        """Verifies GET /api/health is preserved and returns status 'success'."""
        data = health_check()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["message"], "REHABPOSE API is running")
        self.assertEqual(data["service"], "backend")

    def test_pose_status_endpoint(self):
        """Verifies GET /api/pose/status returns active service status."""
        data = pose_service_status(self.pose_service)
        self.assertEqual(data["status"], "active")
        self.assertEqual(data["default_min_visibility"], 0.65)
        self.assertEqual(data["supported_landmarks"], 33)

    def test_estimate_pose_base64_endpoint(self):
        """Verifies POST /api/pose/estimate extracts 33 landmarks from base64 image."""
        payload = PoseEstimateRequest(
            image_base64=self.sample_base64,
            min_visibility=0.65,
        )
        result: PoseEstimationResult = estimate_pose_from_base64(
            payload=payload,
            pose_service=self.pose_service,
        )

        self.assertTrue(result.detected)
        self.assertEqual(result.landmarks_count, 33)
        self.assertEqual(len(result.landmarks), 33)
        self.assertEqual(result.min_visibility_threshold, 0.65)
        self.assertGreater(result.latency_ms, 0.0)

        # Check a specific landmark
        left_shoulder = result.landmarks[11]
        self.assertEqual(left_shoulder.id, 11)
        self.assertEqual(left_shoulder.name, "LEFT_SHOULDER")
        self.assertGreater(left_shoulder.visibility, 0.65)
        self.assertTrue(left_shoulder.is_visible)

    def test_estimate_pose_invalid_base64_returns_400(self):
        """Verifies invalid base64 string raises HTTPException 400 Bad Request."""
        payload = PoseEstimateRequest(image_base64="invalid_not_base64")
        with self.assertRaises(HTTPException) as ctx:
            estimate_pose_from_base64(
                payload=payload,
                pose_service=self.pose_service,
            )
        self.assertEqual(ctx.exception.status_code, 400)


if __name__ == "__main__":
    unittest.main()
