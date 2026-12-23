from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.dependencies import (
    camera_quality_service,
    exercise_service,
    metrics_service,
    pose_service,
    random_forest_service,
    results_service,
    session_service,
    threshold_service,
)
from app.modules.camera.models.frame import FramePayload
from app.modules.camera.services.frame_receiver import FrameReceiver
from app.modules.camera_quality_validation.models.validation_result import (
    CameraQualityReport,
)
from app.modules.evaluation_metrics.models.metric_result import (
    ClassificationMetrics,
    ClassificationMetricsRequest,
    MAERequest,
    MAEResult,
    PerformanceMetrics,
)
from app.modules.exercises.models.exercise_definition import ExerciseDefinition
from app.modules.fixed_thresholds.models.threshold_config import ThresholdConfig
from app.modules.machine_learning.models.prediction import (
    MLModelInfo,
    MLPredictionRequest,
    MLPredictionResponse,
)
from app.modules.pose_estimation.models.landmark import (
    Landmark2D,
    PoseEstimationResult,
)
from app.modules.results.models.session_result import SessionResult
from app.modules.sessions.models.session import CreateSessionRequest, SessionStatus

api_router = APIRouter()


class LandmarkStreamInput(BaseModel):
    """Landmarks + timestamp sent for live pose check or session evaluation."""

    landmarks: list[Landmark2D]
    timestamp_ms: float
    side: str = "right"


class CameraQualityRequest(BaseModel):
    """Input for pre-exercise 5-criteria camera quality validation."""

    exercise_id: str = "elbow_flexion"
    landmarks: list[Landmark2D] = []
    image_base64: str | None = None
    side: str | None = None
    stream_key: str | None = None
    distance_m: float | None = None
    camera_angle_deg: float | None = None
    lux: float | None = None
    occlusion_ratio_pct: float | None = None


_frame_receiver = FrameReceiver()


@api_router.get("/health")
def health_check():
    return {
        "status": "success",
        "message": "REHABPOSE API is running",
        "service": "backend",
    }


# --- Exercises ---
@api_router.get("/exercises", response_model=list[ExerciseDefinition])
def list_exercises():
    return exercise_service.list_exercises()


@api_router.get("/exercises/{exercise_id}", response_model=ExerciseDefinition)
def get_exercise(exercise_id: str):
    exercise = exercise_service.get_exercise(exercise_id)
    if exercise is None:
        raise HTTPException(status_code=404, detail="Exercise not found")
    return exercise


# --- Fixed Thresholds ---
@api_router.get("/thresholds", response_model=list[ThresholdConfig])
def list_thresholds():
    return threshold_service.list_thresholds()


@api_router.get("/thresholds/{exercise_id}", response_model=ThresholdConfig)
def get_thresholds(exercise_id: str):
    thresholds = threshold_service.get_thresholds(exercise_id)
    if thresholds is None:
        raise HTTPException(status_code=404, detail="Thresholds not found")
    return thresholds


# --- Pose Visibility & Camera Quality Validation ---
@api_router.post("/pose/validate", response_model=PoseEstimationResult)
def validate_pose_landmarks(payload: LandmarkStreamInput):
    return pose_service.validate_landmarks(payload.landmarks, side=payload.side)


@api_router.post("/camera/validate-quality", response_model=CameraQualityReport)
def validate_camera_quality(payload: CameraQualityRequest):
    bgr_frame = None
    if payload.image_base64:
        bgr_frame = _frame_receiver.decode_frame(
            FramePayload(
                frame_id=0,
                timestamp_ms=0.0,
                image_base64=payload.image_base64,
            )
        )
    return camera_quality_service.evaluate(
        exercise_id=payload.exercise_id,
        landmarks=payload.landmarks,
        side=payload.side,
        distance_m=payload.distance_m,
        camera_angle_deg=payload.camera_angle_deg,
        lux=payload.lux,
        bgr_frame=bgr_frame,
        occlusion_ratio_pct=payload.occlusion_ratio_pct,
        stream_key=payload.stream_key,
    )


# --- Sessions ---
@api_router.post("/sessions", response_model=SessionStatus)
def create_session(request: CreateSessionRequest):
    try:
        return session_service.create_session(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@api_router.get("/sessions/{session_id}", response_model=SessionStatus)
def get_session(session_id: str):
    session = session_service.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@api_router.post("/sessions/{session_id}/process-landmarks")
def process_session_landmarks(session_id: str, payload: LandmarkStreamInput):
    try:
        return session_service.process_landmarks_direct(
            session_id=session_id,
            landmarks=payload.landmarks,
            timestamp_ms=payload.timestamp_ms,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@api_router.post("/sessions/{session_id}/end", response_model=SessionStatus)
def end_session(session_id: str):
    try:
        return session_service.end_session(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


# --- Results ---
@api_router.get("/results/{session_id}", response_model=SessionResult)
def get_session_results(session_id: str):
    session = session_service.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    tracker = session_service.get_tracker(session_id)
    completed_reps = tracker.completed_repetitions if tracker else []
    return results_service.aggregate_session(session, completed_reps)


# --- Evaluation Metrics ---
@api_router.post("/metrics/classification", response_model=ClassificationMetrics)
def compute_classification_metrics(request: ClassificationMetricsRequest):
    try:
        return metrics_service.compute_classification_metrics(
            y_true=request.y_true, y_pred=request.y_pred, labels=request.labels
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@api_router.post("/metrics/mae", response_model=MAEResult)
def compute_mae(request: MAERequest):
    try:
        return metrics_service.compute_mae(y_true=request.y_true, y_pred=request.y_pred)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


# --- Machine Learning (Offline Stage 8 Random Forest) ---
@api_router.get("/ml/model-info", response_model=MLModelInfo)
def get_ml_model_info():
    try:
        return random_forest_service.get_model_info()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@api_router.post("/ml/predict", response_model=MLPredictionResponse)
def predict_ml_movement(request: MLPredictionRequest):
    try:
        return random_forest_service.predict(request.features)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
