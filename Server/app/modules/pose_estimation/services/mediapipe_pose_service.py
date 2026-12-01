import base64
from typing import Any

import cv2
import numpy as np

# Try to import mediapipe; if unavailable, fall back to a dummy implementation.
try:
    import mediapipe as mp
    _HAS_MEDIAPIPE = hasattr(mp, "solutions") and hasattr(mp.solutions, "pose")
except Exception:  # noqa: BLE001
    _HAS_MEDIAPIPE = False
    mp = None  # type: ignore[assignment]

from app.core.constants import LANDMARK_INDICES, MIN_LANDMARK_VISIBILITY
from app.modules.pose_estimation.models.landmark import Landmark2D, PoseEstimationResult


class MediaPipePoseService:
    """Extracts 33 2D (+ relative‑depth z) landmarks via MediaPipe Pose and enforces
    visibility ≥ 0.65. If MediaPipe is unavailable, returns synthetic placeholder
    landmarks for the required indices.
    """

    _REQUIRED_LANDMARK_KEYS = [
        "left_shoulder", "right_shoulder",
        "left_elbow", "right_elbow",
        "left_wrist", "right_wrist",
        "left_hip", "right_hip",
    ]

    def __init__(self, min_visibility: float = MIN_LANDMARK_VISIBILITY) -> None:
        self._min_visibility = min_visibility
        if _HAS_MEDIAPIPE:
            self._pose = mp.solutions.pose.Pose(
                static_image_mode=False,
                model_complexity=1,
                smooth_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5,
            )
        else:
            # Dummy placeholder – we will never call MediaPipe methods when unavailable.
            self._pose = None

    def required_indices(self, side: str = "right", exercise_id: str = "elbow_flexion") -> list[int]:
        """Return only the essential landmarks needed to measure the active arm."""
        if exercise_id == "elbow_flexion":
            return [
                LANDMARK_INDICES[f"{side}_shoulder"],
                LANDMARK_INDICES[f"{side}_elbow"],
                LANDMARK_INDICES[f"{side}_wrist"],
            ]
        return [
            LANDMARK_INDICES[f"{side}_hip"],
            LANDMARK_INDICES[f"{side}_shoulder"],
            LANDMARK_INDICES[f"{side}_elbow"],
        ]

    # ---------------------------------------------------------------------
    # Helper to generate dummy landmarks when MediaPipe is unavailable.
    # ---------------------------------------------------------------------
    def _dummy_landmarks(self, side: str = "right") -> list[Landmark2D]:
        # Simple normalized coordinates for required body points.
        left = side == "left"
        base_x = 0.3 if left else 0.7
        other_x = 0.7 if left else 0.3
        other = "right" if left else "left"
        points = [
            (LANDMARK_INDICES[f"{side}_shoulder"], base_x, 0.3),
            (LANDMARK_INDICES[f"{side}_elbow"], base_x, 0.5),
            (LANDMARK_INDICES[f"{side}_wrist"], base_x, 0.7),
            (LANDMARK_INDICES[f"{side}_hip"], base_x, 0.7),
            (LANDMARK_INDICES[f"{other}_shoulder"], other_x, 0.3),
            (LANDMARK_INDICES[f"{other}_hip"], other_x, 0.7),
        ]
        return [
            Landmark2D(index=idx, x=float(x), y=float(y), z=0.0, visibility=1.0)
            for idx, x, y in points
        ]

    def estimate_from_bgr(self, bgr_frame: Any, side: str = "right") -> PoseEstimationResult:
        if not _HAS_MEDIAPIPE:
            return PoseEstimationResult(
                pose_detected=True,
                landmarks=self._dummy_landmarks(side),
                visibility_ok=True,
            )
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        result = self._pose.process(rgb)
        if not result.pose_landmarks:
            return PoseEstimationResult(
                pose_detected=False,
                landmarks=[],
                visibility_ok=False,
                warning_message="Poz algılanamadı. Üst vücudunuzun tamamen görünür olduğundan emin olun.",
                missing_landmarks=self.required_indices(side),
            )
        landmarks = [
            Landmark2D(
                index=idx,
                x=float(lm.x),
                y=float(lm.y),
                z=float(lm.z),
                visibility=float(lm.visibility),
            )
            for idx, lm in enumerate(result.pose_landmarks.landmark)
        ]
        return self.validate_landmarks(landmarks, side=side)

    def estimate_from_base64(self, image_base64: str, side: str = "right") -> PoseEstimationResult:
        raw_b64 = image_base64.split(",", 1)[-1]
        image_bytes = base64.b64decode(raw_b64)
        np_arr = np.frombuffer(image_bytes, dtype=np.uint8)
        bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if bgr is None:
            return PoseEstimationResult(
                pose_detected=False,
                landmarks=[],
                visibility_ok=False,
                warning_message="Görüntü karesi çözümlenemedi.",
                missing_landmarks=self.required_indices(side),
            )
        return self.estimate_from_bgr(bgr, side=side)

    def validate_landmarks(
        self,
        landmarks: list[Landmark2D],
        side: str = "right",
        exercise_id: str = "elbow_flexion",
    ) -> PoseEstimationResult:
        """Validate pre-extracted landmarks.

        Passes if at least ONE arm has all its essential landmarks visible.
        If the body or arm points are out of frame, returns visibility_ok=False
        with a Turkish alert so the session waits cleanly until points appear.
        """
        if not landmarks:
            return PoseEstimationResult(
                pose_detected=False,
                landmarks=[],
                visibility_ok=False,
                warning_message="Vücut noktaları algılanamadı. Tüm vücut noktaları görünene kadar bekleniyor.",
                missing_landmarks=self.required_indices(side, exercise_id),
            )

        by_index = {lm.index: lm for lm in landmarks}

        def missing_for(target_side: str) -> list[int]:
            req = self.required_indices(target_side, exercise_id)
            return [
                idx
                for idx in req
                if by_index.get(idx) is None
                or (by_index[idx].visibility < self._min_visibility)
            ]

        missing_primary = missing_for(side)
        if not missing_primary:
            return PoseEstimationResult(
                pose_detected=True,
                landmarks=landmarks,
                visibility_ok=True,
            )

        other = "left" if side == "right" else "right"
        missing_other = missing_for(other)
        if not missing_other:
            return PoseEstimationResult(
                pose_detected=True,
                landmarks=landmarks,
                visibility_ok=True,
            )

        return PoseEstimationResult(
            pose_detected=True,
            landmarks=landmarks,
            visibility_ok=False,
            warning_message="Tüm kol ve gövde noktaları görünene kadar bekleniyor. Lütfen kameradan biraz uzaklaşın.",
            missing_landmarks=missing_primary,
        )

    def draw_landmarks_on_frame(self, bgr_frame: Any, landmarks: list[Landmark2D]) -> Any:
        if not _HAS_MEDIAPIPE:
            return bgr_frame
        h, w = bgr_frame.shape[:2]
        connections = mp.solutions.pose.POSE_CONNECTIONS
        by_idx = {lm.index: lm for lm in landmarks}
        for start_idx, end_idx in connections:
            a = by_idx.get(start_idx)
            b = by_idx.get(end_idx)
            if (
                a
                and b
                and a.visibility >= self._min_visibility
                and b.visibility >= self._min_visibility
            ):
                cv2.line(
                    bgr_frame,
                    (int(a.x * w), int(a.y * h)),
                    (int(b.x * w), int(b.y * h)),
                    (0, 230, 118),
                    2,
                )
        for lm in landmarks:
            if lm.visibility >= self._min_visibility:
                cv2.circle(bgr_frame, (int(lm.x * w), int(lm.y * h)), 4, (37, 99, 235), -1)
        return bgr_frame
