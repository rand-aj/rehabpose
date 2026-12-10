import time
from uuid import uuid4

from app.core.constants import LANDMARK_INDICES, MIN_LANDMARK_VISIBILITY, detect_active_side
from app.modules.calibration.models.calibration_data import BaselineCalibration
from app.modules.calibration.services.calibration_service import CalibrationService
from app.modules.camera_quality_validation.services.camera_quality_service import (
    CameraQualityService,
)
from app.modules.feature_extraction.models.movement_features import (
    CompletedRepetition,
    FeatureExtractionResult,
    RepetitionPhase,
)
from app.modules.feature_extraction.services.feature_service import SessionFeatureTracker
from app.modules.fixed_thresholds.services.threshold_service import ThresholdService
from app.modules.pose_estimation.models.landmark import Landmark2D
from app.modules.pose_estimation.services.mediapipe_pose_service import MediaPipePoseService
from app.modules.sessions.models.session import CreateSessionRequest, SessionStatus


class _DualArmSummaryProxy:
    """Exposes combined completed_repetitions across both arms for results aggregation."""

    def __init__(self, completed_repetitions: list[CompletedRepetition]) -> None:
        self.completed_repetitions = completed_repetitions


class SessionService:
    """Manages ephemeral in-memory exercise sessions with real-time 6-feature extraction.

    Tracks both arms simultaneously when visible so the user is completely free
    to start or switch between right and left arms at any time without restriction.
    """

    CALIBRATION_FRAMES_REQUIRED = 8

    def __init__(
        self,
        pose_service: MediaPipePoseService,
        calibration_service: CalibrationService,
        camera_quality_service: CameraQualityService | None = None,
    ) -> None:
        self._pose_service = pose_service
        self._calibration_service = calibration_service
        self._camera_quality_service = camera_quality_service or CameraQualityService()
        self._sessions: dict[str, SessionStatus] = {}
        self._arm_trackers: dict[str, dict[str, SessionFeatureTracker]] = {}
        self._detected_sides: dict[str, str] = {}

    def create_session(self, request: CreateSessionRequest) -> SessionStatus:
        cfg = ThresholdService().get_thresholds(request.exercise_id)
        if cfg is None:
            raise ValueError(f"Unsupported exercise: {request.exercise_id}")

        if request.calibration_mode == "personalized":
            if not request.physiotherapist_approved:
                raise ValueError(
                    "Kişiselleştirilmiş ROM hedefi için fizyoterapist onayı gereklidir."
                )
            if (
                request.personalized_target_rom_deg is None
                or not (10.0 <= request.personalized_target_rom_deg <= 180.0)
            ):
                raise ValueError(
                    "Geçerli bir kişiselleştirilmiş hedef ROM değeri (10° - 180°) giriniz."
                )
            target_rom = round(request.personalized_target_rom_deg, 2)
        else:
            target_rom = cfg.min_rom

        session_id = str(uuid4())
        status = SessionStatus(
            session_id=session_id,
            exercise_id=request.exercise_id,
            status="calibrating",
            calibration_mode=request.calibration_mode,
            target_rom_deg=target_rom,
            physiotherapist_approved=request.physiotherapist_approved,
            calibration_frames_required=self.CALIBRATION_FRAMES_REQUIRED,
        )
        self._sessions[session_id] = status
        self._arm_trackers[session_id] = {}
        self._detected_sides[session_id] = "unknown"
        self._calibration_service.reset(f"{session_id}:right")
        self._calibration_service.reset(f"{session_id}:left")
        return status

    def get_session(self, session_id: str) -> SessionStatus | None:
        return self._sessions.get(session_id)

    def get_tracker(self, session_id: str) -> _DualArmSummaryProxy | None:
        arms = self._arm_trackers.get(session_id)
        if not arms:
            return None
        reps: list[CompletedRepetition] = []
        for tracker in arms.values():
            reps.extend(tracker.completed_repetitions)
        for idx, rep in enumerate(reps, start=1):
            rep.rep_number = idx
        return _DualArmSummaryProxy(reps)

    def process_frame_base64(
        self, session_id: str, image_base64: str, timestamp_ms: float
    ) -> dict:
        """Process a base64-encoded frame: pose estimation -> calibration or feature extraction."""
        return self._process(session_id, image_base64=image_base64, timestamp_ms=timestamp_ms)

    def process_landmarks_direct(
        self, session_id: str, landmarks: list[Landmark2D], timestamp_ms: float
    ) -> dict:
        """Process pre-extracted landmarks from client-side MediaPipe."""
        return self._process(session_id, landmarks=landmarks, timestamp_ms=timestamp_ms)

    def _is_arm_visible(
        self, by_idx: dict[int, Landmark2D], side: str, exercise_id: str
    ) -> bool:
        """Check if all essential landmarks for this arm are visible above threshold."""
        req = self._pose_service.required_indices(side, exercise_id)
        return all(
            by_idx.get(idx) is not None
            and by_idx[idx].visibility >= MIN_LANDMARK_VISIBILITY
            for idx in req
        )

    def _ensure_arm_tracker(
        self,
        session_id: str,
        exercise_id: str,
        side: str,
        baseline: BaselineCalibration | None = None,
    ) -> SessionFeatureTracker:
        arms = self._arm_trackers.setdefault(session_id, {})
        tracker = arms.get(side)
        if tracker is None:
            if baseline is None:
                # Default neutral baseline when switching to an arm that appeared after calibration
                neutral_primary = 170.0 if exercise_id == "elbow_flexion" else 15.0
                neutral_secondary = 15.0 if exercise_id == "elbow_flexion" else 170.0
                baseline = BaselineCalibration(
                    session_id=session_id,
                    exercise_id=exercise_id,
                    side=side,
                    calibrated=True,
                    baseline_joint_angle_deg=neutral_primary,
                    baseline_secondary_angle_deg=neutral_secondary,
                    baseline_trunk_lean_sideways_deg=0.0,
                    baseline_trunk_lean_depth_deg=0.0,
                    baseline_shoulder_elevation_ratio=0.0,
                    frames_used=1,
                )
            session = self._sessions.get(session_id)
            target_excursion = session.target_rom_deg if session else None
            tracker = SessionFeatureTracker(
                exercise_id=exercise_id,
                side=side,
                baseline=baseline,
                target_excursion_deg=target_excursion,
            )
            arms[side] = tracker
        elif baseline is not None and tracker.baseline is None:
            tracker.set_baseline(baseline)
        return tracker

    def _process(
        self,
        session_id: str,
        image_base64: str | None = None,
        landmarks: list[Landmark2D] | None = None,
        timestamp_ms: float = 0.0,
    ) -> dict:
        t0 = time.perf_counter()
        session = self._sessions.get(session_id)
        if session is None:
            raise KeyError(f"Session not found: {session_id}")
        if session.status == "completed":
            raise ValueError("Session is already completed.")
        session.total_frames += 1

        temp_side = self._detected_sides.get(session_id, "unknown")
        if temp_side == "unknown":
            if landmarks:
                temp_side = detect_active_side({lm.index: lm for lm in landmarks})
            else:
                temp_side = "right"

        if image_base64 is not None:
            pose_result = self._pose_service.estimate_from_base64(
                image_base64, side=temp_side
            )
        else:
            pose_result = self._pose_service.validate_landmarks(
                landmarks or [], side=temp_side, exercise_id=session.exercise_id
            )

        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        if not pose_result.pose_detected or not pose_result.visibility_ok:
            session.visibility_warnings += 1
            for tracker in self._arm_trackers.get(session_id, {}).values():
                tracker.pause_on_tracking_loss(timestamp_ms)
            quality_report = self._camera_quality_service.evaluate(
                exercise_id=session.exercise_id,
                landmarks=pose_result.landmarks,
                side=temp_side,
            )
            return {
                "status": "tracking_lost",
                "visibility_ok": False,
                "pose_detected": pose_result.pose_detected,
                "warning_message": pose_result.warning_message,
                "missing_landmarks": pose_result.missing_landmarks,
                "camera_quality": quality_report.model_dump(),
                "calibrated": session.calibrated,
                "calibration_frames_collected": session.calibration_frames_collected,
                "calibration_frames_required": session.calibration_frames_required,
                "latency_ms": latency_ms,
                "landmarks": [lm.model_dump() for lm in pose_result.landmarks],
                "detected_side": self._detected_sides.get(session_id, "unknown"),
            }

        by_idx = {lm.index: lm for lm in pose_result.landmarks}
        visible_sides = [
            s
            for s in ("right", "left")
            if self._is_arm_visible(by_idx, s, session.exercise_id)
        ]
        if not visible_sides:
            session.visibility_warnings += 1
            for tracker in self._arm_trackers.get(session_id, {}).values():
                tracker.pause_on_tracking_loss(timestamp_ms)
            return {
                "status": "tracking_lost",
                "visibility_ok": False,
                "pose_detected": pose_result.pose_detected,
                "warning_message": "Kol noktaları yeterince görünür değil. Lütfen kameraya göre konumunuzu ayarlayın.",
                "missing_landmarks": pose_result.missing_landmarks,
                "calibrated": session.calibrated,
                "calibration_frames_collected": session.calibration_frames_collected,
                "calibration_frames_required": session.calibration_frames_required,
                "latency_ms": latency_ms,
                "landmarks": [lm.model_dump() for lm in pose_result.landmarks],
                "detected_side": self._detected_sides.get(session_id, "unknown"),
            }

        # --- Initial Calibration Phase (calibrate all visible arms simultaneously) ---
        if not session.calibrated:
            max_frames = session.calibration_frames_collected
            calibration_finished = False
            primary_side = visible_sides[0]

            for s in visible_sides:
                done, frames_so_far, baseline = self._calibration_service.add_calibration_sample(
                    session_id=f"{session_id}:{s}",
                    exercise_id=session.exercise_id,
                    side=s,
                    landmarks=pose_result.landmarks,
                )
                max_frames = max(max_frames, frames_so_far)
                if done and baseline is not None:
                    self._ensure_arm_tracker(
                        session_id, session.exercise_id, s, baseline=baseline
                    )
                    calibration_finished = True
                    primary_side = s

            session.calibration_frames_collected = max_frames
            if calibration_finished:
                session.calibrated = True
                session.status = "active"
                self._detected_sides[session_id] = primary_side
                session.detected_side = primary_side

            return {
                "status": "calibrating",
                "visibility_ok": True,
                "pose_detected": True,
                "calibrated": session.calibrated,
                "calibration_frames_collected": session.calibration_frames_collected,
                "calibration_frames_required": session.calibration_frames_required,
                "latency_ms": latency_ms,
                "landmarks": [lm.model_dump() for lm in pose_result.landmarks],
                "detected_side": self._detected_sides.get(session_id, primary_side),
            }

        # --- Active Feature Extraction Phase (both arms free) ---
        results_by_side: dict[str, FeatureExtractionResult] = {}
        for s in visible_sides:
            tracker = self._ensure_arm_tracker(session_id, session.exercise_id, s)
            results_by_side[s] = tracker.update(pose_result.landmarks, timestamp_ms)

        # Pick which arm's live telemetry to spotlight:
        # 1) Prefer an arm currently mid-rep (MOVING / TARGET_POSITION / RETURNING / COMPLETED)
        # 2) Otherwise prefer the arm with greater excursion from its baseline
        # 3) Fallback to previously active side if visible
        active_side = visible_sides[0]
        last_side = self._detected_sides.get(session_id)
        if last_side in results_by_side:
            active_side = last_side

        best_excursion = -1.0
        for s, res in results_by_side.items():
            tracker = self._arm_trackers[session_id][s]
            exc = tracker.compute_directional_excursion(res.joint_angle_deg)
            in_motion = res.repetition_phase != RepetitionPhase.START_POSITION
            score = exc + (1000.0 if in_motion else 0.0)
            if score > best_excursion and (in_motion or exc > 12.0):
                best_excursion = score
                active_side = s

        self._detected_sides[session_id] = active_side
        session.detected_side = active_side

        # Total repetitions across BOTH arms combined
        total_reps = sum(
            t.repetition_count for t in self._arm_trackers[session_id].values()
        )
        session.repetition_count = total_reps

        active_features = results_by_side[active_side].model_copy(
            update={"repetition_count": total_reps}
        )

        return {
            "status": "active",
            "visibility_ok": True,
            "pose_detected": True,
            "calibrated": True,
            "calibration_mode": session.calibration_mode,
            "target_rom_deg": session.target_rom_deg,
            "latency_ms": latency_ms,
            "landmarks": [lm.model_dump() for lm in pose_result.landmarks],
            "features": active_features.model_dump(),
            "detected_side": active_side,
        }

    def end_session(self, session_id: str) -> SessionStatus:
        session = self._sessions.get(session_id)
        if session is None:
            raise KeyError(f"Session not found: {session_id}")
        session.status = "completed"
        self._calibration_service.reset(f"{session_id}:right")
        self._calibration_service.reset(f"{session_id}:left")
        self._camera_quality_service.reset(session_id)
        return session
