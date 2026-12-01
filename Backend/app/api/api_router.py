from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.core.dependencies import get_feature_service, get_pose_service
from app.modules.feature_extraction.models.movement_features import (
    AngularVelocityRequest,
    AngularVelocityResult,
    FeatureExtractionRequest,
    KinematicFrameFeatures,
)
from app.modules.feature_extraction.services.feature_service import FeatureService
from app.modules.pose_estimation.models.landmark import (
    PoseEstimateRequest,
    PoseEstimationResult,
)
from app.modules.pose_estimation.services.mediapipe_pose_service import (
    MediaPipePoseService,
)

api_router = APIRouter()


# ============================================================================
# Core Health Check Endpoint (Preserved)
# ============================================================================

@api_router.get("/health")
def health_check():
    """Health check endpoint to verify backend service status."""
    return {
        "status": "success",
        "message": "REHABPOSE API is running",
        "service": "backend",
    }


# ============================================================================
# Pose Estimation Endpoints (Preserved)
# ============================================================================

@api_router.get("/pose/status")
def pose_service_status(
    pose_service: MediaPipePoseService = Depends(get_pose_service),
):
    """Returns configuration and health status of the MediaPipe Pose Landmarker service."""
    return {
        "status": "active",
        "model_path": pose_service.model_path,
        "default_min_visibility": pose_service.min_visibility,
        "supported_landmarks": 33,
    }


@api_router.post(
    "/pose/estimate",
    response_model=PoseEstimationResult,
    summary="Estimate 33 body landmarks from base64 image",
)
def estimate_pose_from_base64(
    payload: PoseEstimateRequest,
    pose_service: MediaPipePoseService = Depends(get_pose_service),
):
    """Processes a base64-encoded image and extracts 33 body landmarks."""
    try:
        return pose_service.estimate_from_base64(
            base64_str=payload.image_base64,
            min_visibility=payload.min_visibility,
        )
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err
    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Pose estimation error: {err}",
        ) from err


@api_router.post(
    "/pose/estimate-raw",
    response_model=PoseEstimationResult,
    summary="Estimate 33 body landmarks from raw binary image bytes",
)
async def estimate_pose_from_raw_bytes(
    request: Request,
    min_visibility: float = 0.65,
    pose_service: MediaPipePoseService = Depends(get_pose_service),
):
    """Processes raw binary image bytes (JPEG/PNG/WebP) and extracts 33 body landmarks."""
    body = await request.body()
    if not body:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Request body cannot be empty. Send raw image binary bytes.",
        )

    try:
        return pose_service.estimate_from_bytes(
            image_bytes=body,
            min_visibility=min_visibility,
        )
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err
    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Pose estimation error: {err}",
        ) from err


# ============================================================================
# Feature Extraction Endpoints (New)
# ============================================================================

@api_router.post(
    "/features/calculate-angles",
    response_model=KinematicFrameFeatures,
    summary="Calculate 2D joint angles, ROM, and compensations from 33 landmarks",
)
def calculate_kinematic_angles(
    payload: FeatureExtractionRequest,
    feature_service: FeatureService = Depends(get_feature_service),
):
    """Calculates internal and clinical flexion angles, plus 2D compensatory features.

    Accounts for image aspect ratio and checks visibility >= 0.65.
    """
    aspect_ratio = payload.aspect_ratio
    if aspect_ratio is None:
        if payload.image_width and payload.image_height and payload.image_height > 0:
            aspect_ratio = payload.image_width / payload.image_height
        else:
            aspect_ratio = 1.0

    try:
        return feature_service.extract_frame_features(
            landmarks=payload.landmarks,
            exercise_type=payload.exercise_type,
            side=payload.side,
            timestamp=payload.timestamp,
            aspect_ratio=aspect_ratio,
            min_visibility_threshold=payload.min_visibility_threshold,
        )
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err
    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Feature extraction error: {err}",
        ) from err


@api_router.post(
    "/features/angular-velocity",
    response_model=AngularVelocityResult,
    summary="Calculate angular velocity and Range of Motion between two time states",
)
def calculate_velocity_and_rom(
    payload: AngularVelocityRequest,
    feature_service: FeatureService = Depends(get_feature_service),
):
    """Calculates instantaneous angular velocity (|Δθ| / Δt) and Range of Motion."""
    try:
        velocity = feature_service.calculate_angular_velocity(
            current_angle=payload.current_angle,
            previous_angle=payload.previous_angle,
            current_timestamp=payload.current_timestamp,
            previous_timestamp=payload.previous_timestamp,
        )

        min_a = (
            payload.min_angle_observed
            if payload.min_angle_observed is not None
            else min(payload.current_angle, payload.previous_angle)
        )
        max_a = (
            payload.max_angle_observed
            if payload.max_angle_observed is not None
            else max(payload.current_angle, payload.previous_angle)
        )
        rom = feature_service.calculate_rom(min_angle=min_a, max_angle=max_a)

        return AngularVelocityResult(
            angular_velocity=velocity,
            delta_angle=round(payload.current_angle - payload.previous_angle, 2),
            delta_time=round(payload.current_timestamp - payload.previous_timestamp, 4),
            range_of_motion=rom,
        )
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err
