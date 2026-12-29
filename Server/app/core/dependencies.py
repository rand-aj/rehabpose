from app.core.config import settings
from app.modules.calibration.services.calibration_service import CalibrationService
from app.modules.camera_quality_validation.services.camera_quality_service import (
    CameraQualityService,
)
from app.modules.evaluation_metrics.services.metrics_service import MetricsService
from app.modules.exercises.services.exercise_service import ExerciseService
from app.modules.fixed_thresholds.services.threshold_service import ThresholdService
from app.modules.machine_learning.services.random_forest_service import (
    RandomForestService,
)
from app.modules.pose_estimation.services.mediapipe_pose_service import MediaPipePoseService
from app.modules.results.services.results_service import ResultsService
from app.modules.sessions.services.session_service import SessionService

exercise_service = ExerciseService()
threshold_service = ThresholdService()
pose_service = MediaPipePoseService()
calibration_service = CalibrationService()
camera_quality_service = CameraQualityService()
session_service = SessionService(
    pose_service=pose_service,
    calibration_service=calibration_service,
    camera_quality_service=camera_quality_service,
)
results_service = ResultsService()
metrics_service = MetricsService()
random_forest_service = RandomForestService(model_path=settings.model_path)
