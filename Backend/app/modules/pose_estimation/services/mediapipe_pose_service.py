import base64
import time
from pathlib import Path
from typing import Optional
import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import (
    PoseLandmarker,
    PoseLandmarkerOptions,
    RunningMode,
)

from app.core.config import settings
from app.core.constants import (
    DEFAULT_MIN_LANDMARK_VISIBILITY,
    LANDMARK_NAMES,
    NUM_POSE_LANDMARKS,
    UPPER_BODY_JOINTS,
)
from app.modules.pose_estimation.models.landmark import (
    LandmarkPoint,
    PoseEstimationResult,
)


class MediaPipePoseService:
    """Service encapsulating Google MediaPipe Tasks Pose Landmarker for real-time 33 2D/3D skeletal landmark extraction."""

    def __init__(
        self,
        model_path: Optional[str] = None,
        min_visibility: Optional[float] = None,
        min_detection_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
    ) -> None:
        self.min_visibility = (
            min_visibility
            if min_visibility is not None
            else settings.min_landmark_visibility or DEFAULT_MIN_LANDMARK_VISIBILITY
        )
        self.model_path = model_path or settings.pose_model_path

        if not Path(self.model_path).is_file():
            raise FileNotFoundError(
                f"MediaPipe Pose Landmarker model file not found at: {self.model_path}. "
                f"Please ensure pose_landmarker_lite.task is downloaded in models/pose_estimation/."
            )

        base_options = BaseOptions(model_asset_path=self.model_path)
        options = PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=RunningMode.IMAGE,
            min_pose_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
            num_poses=1,
        )
        self._landmarker = PoseLandmarker.create_from_options(options)

    def estimate_from_bgr(
        self,
        bgr_image: np.ndarray,
        min_visibility: Optional[float] = None,
    ) -> PoseEstimationResult:
        """Extracts 33 body landmarks from an in-memory OpenCV BGR image array.

        Args:
            bgr_image: NumPy BGR image array.
            min_visibility: Optional threshold override for visibility checks.

        Returns:
            PoseEstimationResult containing landmarks, detection flag, and visibility status.
        """
        if bgr_image is None or not isinstance(bgr_image, np.ndarray):
            raise ValueError("Provided image is None or not a valid NumPy array.")

        if bgr_image.size == 0 or len(bgr_image.shape) != 3 or bgr_image.shape[2] != 3:
            raise ValueError(
                f"Invalid image dimensions: {getattr(bgr_image, 'shape', None)}. "
                f"Expected 3-channel (H, W, 3) BGR image."
            )

        active_visibility_threshold = (
            min_visibility if min_visibility is not None else self.min_visibility
        )

        # Convert OpenCV BGR to RGB for MediaPipe Tasks
        rgb_image = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)

        start_time = time.perf_counter()
        detection_result = self._landmarker.detect(mp_image)
        latency_ms = round((time.perf_counter() - start_time) * 1000.0, 2)

        if not detection_result.pose_landmarks or len(detection_result.pose_landmarks) == 0:
            return PoseEstimationResult(
                detected=False,
                landmarks_count=0,
                landmarks=[],
                min_visibility_threshold=active_visibility_threshold,
                all_required_visible=False,
                warning_message="Görüntüde insan vücudu veya poz algılanamadı.",
                latency_ms=latency_ms,
            )

        pose_landmarks = detection_result.pose_landmarks[0]
        parsed_landmarks: list[LandmarkPoint] = []
        low_visibility_upper_joints: list[str] = []

        for idx, lm in enumerate(pose_landmarks):
            vis = float(getattr(lm, "visibility", 1.0))
            is_vis = vis >= active_visibility_threshold
            name = LANDMARK_NAMES.get(idx, f"LANDMARK_{idx}")

            if idx in UPPER_BODY_JOINTS and not is_vis:
                low_visibility_upper_joints.append(name)

            parsed_landmarks.append(
                LandmarkPoint(
                    id=idx,
                    name=name,
                    x=float(lm.x),
                    y=float(lm.y),
                    z=float(lm.z),
                    visibility=round(vis, 4),
                    presence=round(float(getattr(lm, "presence", 1.0)), 4),
                    is_visible=is_vis,
                )
            )

        all_required_visible = len(low_visibility_upper_joints) == 0
        warning_message: Optional[str] = None

        if not all_required_visible:
            warning_message = (
                f"Kritik üst gövde eklemlerinde düşük görünürlük tespit edildi (< {active_visibility_threshold}): "
                f"{', '.join(low_visibility_upper_joints[:3])}."
            )

        return PoseEstimationResult(
            detected=True,
            landmarks_count=len(parsed_landmarks),
            landmarks=parsed_landmarks,
            min_visibility_threshold=active_visibility_threshold,
            all_required_visible=all_required_visible,
            warning_message=warning_message,
            latency_ms=latency_ms,
        )

    def estimate_from_bytes(
        self,
        image_bytes: bytes,
        min_visibility: Optional[float] = None,
    ) -> PoseEstimationResult:
        """Decodes raw in-memory image bytes (JPEG/PNG/WebP) and runs pose estimation.

        Does NOT write to disk or transmit data externally.
        """
        if not image_bytes:
            raise ValueError("Received empty image byte buffer.")

        np_buffer = np.frombuffer(image_bytes, np.uint8)
        bgr_image = cv2.imdecode(np_buffer, cv2.IMREAD_COLOR)

        if bgr_image is None:
            raise ValueError(
                "Could not decode image bytes. Unsupported or corrupted image format."
            )

        return self.estimate_from_bgr(bgr_image, min_visibility=min_visibility)

    def estimate_from_base64(
        self,
        base64_str: str,
        min_visibility: Optional[float] = None,
    ) -> PoseEstimationResult:
        """Decodes a base64-encoded image string and runs pose estimation.

        Supports both standard base64 and data URLs (e.g. data:image/jpeg;base64,...).
        """
        if not base64_str or not isinstance(base64_str, str):
            raise ValueError("Base64 string cannot be empty.")

        clean_base64 = base64_str
        if "," in clean_base64:
            clean_base64 = clean_base64.split(",", 1)[1]

        try:
            image_bytes = base64.b64decode(clean_base64)
        except Exception as exc:
            raise ValueError(f"Failed to decode base64 string: {exc}") from exc

        return self.estimate_from_bytes(image_bytes, min_visibility=min_visibility)

    def close(self) -> None:
        """Closes the underlying MediaPipe landmarker."""
        if hasattr(self, "_landmarker") and self._landmarker:
            self._landmarker.close()
            self._landmarker = None

    def __enter__(self) -> "MediaPipePoseService":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()
