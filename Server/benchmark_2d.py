"""Automated 2D technical benchmark for camera quality, latency, visibility rejection, and MAE."""

import argparse
import math
import sys
import time
from pathlib import Path

# Allow running directly from Server/
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.core.dependencies import (
    calibration_service,
    metrics_service,
    pose_service,
    results_service,
)
from app.modules.camera_quality_validation.services.camera_quality_service import (
    CameraQualityService,
)
from app.modules.pose_estimation.models.landmark import Landmark2D
from app.modules.sessions.models.session import CreateSessionRequest
from app.modules.sessions.services.session_service import SessionService


def make_synthetic_landmarks(elbow_angle_deg: float = 170.0, visibility: float = 0.95) -> list[Landmark2D]:
    """Generate synthetic MediaPipe-style 2D landmarks for right-arm elbow flexion."""
    # Shoulder at (0.4, 0.35), Elbow at (0.4, 0.55)
    # Elbow angle = angle between upper arm (elbow->shoulder) and forearm (elbow->wrist).
    # Upper arm points straight up (0, -1). Rotate forearm by elbow_angle_deg from (0, -1).
    rad = math.radians(elbow_angle_deg)
    forearm_len = 0.18
    wrist_x = 0.4 + forearm_len * math.sin(rad)
    wrist_y = 0.55 - forearm_len * math.cos(rad)

    coords = {
        0: (0.50, 0.20),   # nose
        11: (0.60, 0.35),  # left shoulder
        12: (0.40, 0.35),  # right shoulder
        13: (0.40, 0.55),  # right elbow
        14: (0.60, 0.55),  # left elbow
        15: (wrist_x, wrist_y),  # right wrist
        16: (0.60, 0.73),  # left wrist
        23: (0.56, 0.65),  # left hip
        24: (0.44, 0.65),  # right hip
    }
    return [
        Landmark2D(index=idx, x=x, y=y, z=0.0, visibility=visibility)
        for idx, (x, y) in coords.items()
    ]


def run_camera_quality_benchmark() -> None:
    print("\n=== 1. Camera Quality Validation Scenarios (Synthetic) ===")
    svc = CameraQualityService(stability_frames=1)
    valid_lms = make_synthetic_landmarks(elbow_angle_deg=170.0, visibility=0.95)

    scenarios = [
        ("Distance: too close (1.0m)", dict(distance_m=1.0, camera_angle_deg=15.0, lux=300.0, occlusion_ratio_pct=0.0, landmarks=valid_lms)),
        ("Distance: valid (2.0m)", dict(distance_m=2.0, camera_angle_deg=15.0, lux=300.0, occlusion_ratio_pct=0.0, landmarks=valid_lms)),
        ("Distance: too far (3.5m)", dict(distance_m=3.5, camera_angle_deg=15.0, lux=300.0, occlusion_ratio_pct=0.0, landmarks=valid_lms)),
        ("Angle: frontal (0 deg)", dict(distance_m=2.0, camera_angle_deg=0.0, lux=300.0, occlusion_ratio_pct=0.0, landmarks=valid_lms)),
        ("Angle: too steep (60 deg)", dict(distance_m=2.0, camera_angle_deg=60.0, lux=300.0, occlusion_ratio_pct=0.0, landmarks=valid_lms)),
        ("Lighting: too dark (20 lux)", dict(distance_m=2.0, camera_angle_deg=15.0, lux=20.0, occlusion_ratio_pct=0.0, landmarks=valid_lms)),
        ("Lighting: valid (300 lux)", dict(distance_m=2.0, camera_angle_deg=15.0, lux=300.0, occlusion_ratio_pct=0.0, landmarks=valid_lms)),
        ("Lighting: too bright (1500 lux)", dict(distance_m=2.0, camera_angle_deg=15.0, lux=1500.0, occlusion_ratio_pct=0.0, landmarks=valid_lms)),
        ("Occlusion: occluded (35%)", dict(distance_m=2.0, camera_angle_deg=15.0, lux=300.0, occlusion_ratio_pct=35.0, landmarks=valid_lms)),
        ("Visibility: low landmarks (0.2)", dict(distance_m=2.0, camera_angle_deg=15.0, lux=300.0, occlusion_ratio_pct=0.0, landmarks=make_synthetic_landmarks(170.0, visibility=0.2))),
    ]

    print(f"{'Scenario':<34} | {'Status':<14} | {'CanStart':<8}")
    print("-" * 64)
    for name, kwargs in scenarios:
        report = svc.evaluate(exercise_id="elbow_flexion", side="right", **kwargs)
        print(f"{name:<34} | {report.overall_status:<14} | {str(report.can_start_exercise):<8}")


def run_session_pipeline_benchmark(target_reps: int = 5) -> None:
    print(f"\n=== 2. 2D Pipeline Benchmark ({target_reps} Synthetic Reps + 10 Low-Visibility Frames) ===")
    svc = SessionService(pose_service=pose_service, calibration_service=calibration_service)
    session = svc.create_session(
        CreateSessionRequest(exercise_id="elbow_flexion", calibration_mode="fixed")
    )

    latencies_ms: list[float] = []
    ts = 0.0
    dt_ms = 80.0

    # 8 calibration frames at 170 deg
    for _ in range(10):
        t0 = time.perf_counter()
        svc.process_landmarks_direct(session.session_id, make_synthetic_landmarks(170.0, 0.95), ts)
        latencies_ms.append((time.perf_counter() - t0) * 1000.0)
        ts += dt_ms

    # Perform target_reps repetitions: 170 -> 40 -> 170
    angles = list(range(170, 35, -15)) + list(range(40, 175, 15))
    for _ in range(target_reps):
        for ang in angles:
            t0 = time.perf_counter()
            svc.process_landmarks_direct(session.session_id, make_synthetic_landmarks(float(ang), 0.95), ts)
            latencies_ms.append((time.perf_counter() - t0) * 1000.0)
            ts += dt_ms

    # Inject 10 low-visibility frames
    for _ in range(10):
        t0 = time.perf_counter()
        svc.process_landmarks_direct(session.session_id, make_synthetic_landmarks(170.0, 0.15), ts)
        latencies_ms.append((time.perf_counter() - t0) * 1000.0)
        ts += dt_ms

    ended = svc.end_session(session.session_id)
    tracker = svc.get_tracker(session.session_id)
    reps = tracker.completed_repetitions if tracker else []
    result = results_service.aggregate_session(ended, reps)

    perf = metrics_service.compute_performance_metrics(latencies_ms)
    mae = metrics_service.compute_mae([float(target_reps)], [float(result.total_repetitions)])

    print(f"Total frames processed        : {result.total_frames}")
    print(f"Low-visibility rejected frames: {result.visibility_warnings_count} ({result.low_visibility_rejection_rate_pct}%)")
    print(f"Expected reps / Predicted reps: {target_reps} / {result.total_repetitions}")
    print(f"Repetition MAE (per session)  : {mae.mae}")
    print(f"Backend avg / max latency     : {perf.avg_latency_ms} ms / {perf.max_latency_ms} ms")
    print(f"Backend theoretical max FPS   : {perf.fps}")


def main() -> None:
    parser = argparse.ArgumentParser(description="RehabPose 2D Technical Benchmark")
    parser.add_argument("--y-true", type=float, nargs="+", help="Manual repetition counts per session")
    parser.add_argument("--y-pred", type=float, nargs="+", help="System repetition counts per session")
    args = parser.parse_args()

    run_camera_quality_benchmark()
    run_session_pipeline_benchmark(target_reps=5)

    if args.y_true and args.y_pred:
        mae = metrics_service.compute_mae(args.y_true, args.y_pred)
        print("\n=== 3. Manual Session MAE ===")
        print(f"Sessions (n={mae.count}) | MAE = {mae.mae} reps/session")


if __name__ == "__main__":
    main()
