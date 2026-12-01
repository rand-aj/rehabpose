from functools import lru_cache

from app.modules.feature_extraction.services.feature_service import FeatureService
from app.modules.pose_estimation.services.mediapipe_pose_service import (
    MediaPipePoseService,
)


@lru_cache()
def get_pose_service() -> MediaPipePoseService:
    """Provides a singleton cached instance of MediaPipePoseService."""
    return MediaPipePoseService()


@lru_cache()
def get_feature_service() -> FeatureService:
    """Provides a singleton cached instance of FeatureService."""
    return FeatureService()
