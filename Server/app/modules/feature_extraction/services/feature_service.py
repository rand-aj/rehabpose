from app.core.constants import LANDMARK_INDICES, MIN_LANDMARK_VISIBILITY
from app.modules.calibration.models.calibration_data import BaselineCalibration
from app.modules.feature_extraction.models.movement_features import (
    CompensatoryMovementStatus,
    CompletedRepetition,
    FeatureExtractionResult,
    RepetitionPhase,
)
from app.modules.feature_extraction.services.angle_calculator import (
    calculate_angle_difference_deg,
    calculate_elbow_angle,
    calculate_shoulder_angle,
    calculate_shoulder_elevation_ratio,
    calculate_trunk_lean_depth_deg,
    calculate_trunk_lean_sideways_deg,
)
from app.modules.fixed_thresholds.services.threshold_service import ThresholdService
from app.modules.pose_estimation.models.landmark import Landmark2D

_THRESHOLD_SERVICE = ThresholdService()


class SessionFeatureTracker:
    """Stateful real-time extractor for all 6 kinematic movement features."""

    def __init__(
        self,
        exercise_id: str,
        side: str = "right",
        baseline: BaselineCalibration | None = None,
        aspect_ratio: float = 1.0,
        angle_alpha: float = 0.55,
        velocity_alpha: float = 0.5,
        start_tolerance_deg: float | None = None,
        move_hysteresis_deg: float = 12.0,
        target_excursion_deg: float | None = None,
        min_duration_s: float | None = None,
        max_duration_s: float | None = None,
        stall_timeout_s: float | None = None,
        max_shoulder_raise_during_elbow_deg: float = 50.0,
        min_elbow_angle_during_shoulder_deg: float | None = None,
        trunk_sideways_threshold_deg: float | None = None,
        shoulder_elev_threshold: float | None = None,
        comp_debounce_frames: int = 3,
    ) -> None:
        self.exercise_id = exercise_id
        self.side = side
        self.baseline = baseline
        self._aspect_ratio = aspect_ratio
        self._angle_alpha = angle_alpha
        self._velocity_alpha = velocity_alpha

        cfg = _THRESHOLD_SERVICE.get_thresholds(exercise_id)
        self._start_tolerance = (
            start_tolerance_deg
            if start_tolerance_deg is not None
            else (cfg.start_angle_max if cfg else 25.0)
        )
        self._move_hysteresis = move_hysteresis_deg
        self._target_excursion = (
            target_excursion_deg
            if target_excursion_deg is not None
            else (cfg.min_rom if cfg else (105.0 if exercise_id == "elbow_flexion" else 125.0))
        )
        self._min_duration_s = (
            min_duration_s if min_duration_s is not None else (cfg.min_duration_s if cfg else 0.6)
        )
        self._max_duration_s = (
            max_duration_s if max_duration_s is not None else (cfg.max_duration_s if cfg else 12.0)
        )
        self._stall_timeout_s = (
            stall_timeout_s if stall_timeout_s is not None else (cfg.stall_timeout_s if cfg else 4.0)
        )
        self._max_shoulder_raise_during_elbow = max_shoulder_raise_during_elbow_deg
        if min_elbow_angle_during_shoulder_deg is not None:
            self._min_elbow_angle_during_shoulder = min_elbow_angle_during_shoulder_deg
        elif cfg and cfg.max_elbow_flexion_deg is not None:
            self._min_elbow_angle_during_shoulder = 180.0 - cfg.max_elbow_flexion_deg
        else:
            self._min_elbow_angle_during_shoulder = 145.0

        self._trunk_sideways_threshold = (
            trunk_sideways_threshold_deg
            if trunk_sideways_threshold_deg is not None
            else (cfg.max_trunk_lean_deg if cfg else 15.0)
        )
        self._shoulder_elev_threshold = (
            shoulder_elev_threshold
            if shoulder_elev_threshold is not None
            else (cfg.max_shoulder_elevation_ratio if cfg else 0.12)
        )
        self._comp_debounce_frames = max(1, comp_debounce_frames)

        self.reset_rom()
        self.repetition_count: int = 0
        self.phase: RepetitionPhase = RepetitionPhase.START_POSITION
        self.completed_repetitions: list[CompletedRepetition] = []
        self._smoothed_angle: float | None = None
        self._smoothed_secondary_angle: float | None = None
        self._smoothed_velocity: float = 0.0
        self._prev_angle: float | None = None
        self._prev_ts_ms: float | None = None
        self._move_start_ts_ms: float | None = None
        self._pause_started_ts_ms: float | None = None
        self._last_motion_ts_ms: float | None = None
        self._last_motion_angle: float | None = None
        self._last_completed_duration_s: float = 0.0
        self._rep_min_angle: float | None = None
        self._rep_max_angle: float | None = None
        self._rep_comp_types: set[str] = set()
        self._peak_excursion: float = 0.0
        self._rep_valid_for_exercise: bool = True
        self._rep_invalid_reason: str | None = None
        self._comp_streak: int = 0

    def reset_rom(self) -> None:
        self.min_angle_deg: float | None = None
        self.max_angle_deg: float | None = None

    def set_baseline(self, baseline: BaselineCalibration) -> None:
        self.baseline = baseline
        self.reset_rom()

    def pause_on_tracking_loss(self, timestamp_ms: float | None = None) -> None:
        """Pause velocity and movement duration timers during tracking loss."""
        if timestamp_ms is not None and self._pause_started_ts_ms is None:
            self._pause_started_ts_ms = timestamp_ms
        self._prev_ts_ms = None
        self._prev_angle = None
        self._smoothed_velocity = 0.0

    @staticmethod
    def _is_visible(lm: Landmark2D | None) -> bool:
        return lm is not None and lm.visibility >= MIN_LANDMARK_VISIBILITY

    def _current_result(self, timestamp_ms: float) -> FeatureExtractionResult:
        """Return frozen state when required landmarks are missing or low-visibility."""
        angle = (
            self._smoothed_angle
            if self._smoothed_angle is not None
            else (self.baseline.baseline_joint_angle_deg if self.baseline else 0.0)
        )
        min_a = self.min_angle_deg if self.min_angle_deg is not None else angle
        max_a = self.max_angle_deg if self.max_angle_deg is not None else angle
        return FeatureExtractionResult(
            timestamp_ms=timestamp_ms,
            joint_angle_deg=round(angle, 2),
            raw_joint_angle_deg=round(angle, 2),
            min_angle_deg=round(min_a, 2),
            max_angle_deg=round(max_a, 2),
            rom_deg=round(max_a - min_a, 2),
            angular_velocity_deg_s=0.0,
            angular_speed_deg_s=0.0,
            movement_duration_s=0.0,
            last_completed_duration_s=round(self._last_completed_duration_s, 2),
            compensatory=CompensatoryMovementStatus(
                detected=False, reliable=False, types=[], messages=[]
            ),
            repetition_count=self.repetition_count,
            repetition_phase=self.phase,
            completed_repetition=None,
            exercise_match=True,
            feedback_message=None,
        )

    def compute_directional_excursion(self, smoothed_angle: float) -> float:
        """Compute excursion strictly in the expected direction of the selected exercise."""
        if self.baseline is None:
            return 0.0
        base = self.baseline.baseline_joint_angle_deg
        if self.exercise_id == "elbow_flexion":
            return max(0.0, base - smoothed_angle)
        if self.exercise_id == "shoulder_flexion":
            return max(0.0, smoothed_angle - base)
        return abs(smoothed_angle - base)

    def _validate_exercise_form(self, smoothed_secondary: float) -> tuple[bool, str | None]:
        """Verify that the performed motion matches the selected exercise."""
        if self.exercise_id == "elbow_flexion":
            base_shoulder = (
                self.baseline.baseline_secondary_angle_deg
                if self.baseline is not None
                and self.baseline.baseline_secondary_angle_deg is not None
                else 15.0
            )
            shoulder_raise = smoothed_secondary - base_shoulder
            if (
                shoulder_raise > self._max_shoulder_raise_during_elbow
                or smoothed_secondary > 55.0
            ):
                return (
                    False,
                    "Üst kolunuzu yanınızda sabit tutun (omzunuzu kaldırmaktan kaçının).",
                )
            return True, None

        if self.exercise_id == "shoulder_flexion":
            if smoothed_secondary < self._min_elbow_angle_during_shoulder:
                return (
                    False,
                    "Kolunuzu kaldırırken dirseğinizi düz tutun.",
                )
            return True, None

        return True, None

    def _reset_active_rep(self) -> None:
        self._move_start_ts_ms = None
        self._pause_started_ts_ms = None
        self._last_motion_ts_ms = None
        self._last_motion_angle = None
        self._peak_excursion = 0.0
        self._rep_valid_for_exercise = True
        self._rep_invalid_reason = None

    def update(
        self, landmarks: list[Landmark2D], timestamp_ms: float
    ) -> FeatureExtractionResult:
        by_idx = {lm.index: lm for lm in landmarks}
        other = "left" if self.side == "right" else "right"

        shoulder = by_idx.get(LANDMARK_INDICES[f"{self.side}_shoulder"])
        elbow = by_idx.get(LANDMARK_INDICES[f"{self.side}_elbow"])
        wrist = by_idx.get(LANDMARK_INDICES[f"{self.side}_wrist"])
        hip = by_idx.get(LANDMARK_INDICES[f"{self.side}_hip"])
        opp_shoulder = by_idx.get(LANDMARK_INDICES[f"{other}_shoulder"])
        opp_hip = by_idx.get(LANDMARK_INDICES[f"{other}_hip"])

        if not self._is_visible(shoulder) or not self._is_visible(elbow):
            self.pause_on_tracking_loss(timestamp_ms)
            return self._current_result(timestamp_ms)

        # Resume movement timer cleanly after tracking loss
        if self._pause_started_ts_ms is not None:
            paused_ms = max(0.0, timestamp_ms - self._pause_started_ts_ms)
            if self._move_start_ts_ms is not None:
                self._move_start_ts_ms += paused_ms
            if self._last_motion_ts_ms is not None:
                self._last_motion_ts_ms += paused_ms
            self._pause_started_ts_ms = None

        # 1. Joint Angle (primary + secondary for exercise matching)
        if self.exercise_id == "elbow_flexion":
            if not self._is_visible(wrist):
                self.pause_on_tracking_loss(timestamp_ms)
                return self._current_result(timestamp_ms)
            raw_angle = calculate_elbow_angle(
                shoulder, elbow, wrist, aspect_ratio=self._aspect_ratio
            )
            raw_secondary = (
                calculate_shoulder_angle(
                    hip, shoulder, elbow, aspect_ratio=self._aspect_ratio
                )
                if self._is_visible(hip)
                else 15.0
            )
        elif self.exercise_id == "shoulder_flexion":
            if not self._is_visible(hip):
                self.pause_on_tracking_loss(timestamp_ms)
                return self._current_result(timestamp_ms)
            raw_angle = calculate_shoulder_angle(
                hip, shoulder, elbow, aspect_ratio=self._aspect_ratio
            )
            raw_secondary = (
                calculate_elbow_angle(
                    shoulder, elbow, wrist, aspect_ratio=self._aspect_ratio
                )
                if self._is_visible(wrist)
                else 170.0
            )
        else:
            raise ValueError(f"Unsupported exercise: {self.exercise_id}")

        if self._smoothed_angle is None:
            smoothed_angle = raw_angle
            smoothed_secondary = raw_secondary
        else:
            smoothed_angle = (
                self._angle_alpha * raw_angle
                + (1.0 - self._angle_alpha) * self._smoothed_angle
            )
            smoothed_secondary = (
                self._angle_alpha * raw_secondary
                + (1.0 - self._angle_alpha)
                * (self._smoothed_secondary_angle or raw_secondary)
            )
        self._smoothed_angle = smoothed_angle
        self._smoothed_secondary_angle = smoothed_secondary

        # 2. ROM = theta_max - theta_min (from valid frames)
        if self.min_angle_deg is None or smoothed_angle < self.min_angle_deg:
            self.min_angle_deg = smoothed_angle
        if self.max_angle_deg is None or smoothed_angle > self.max_angle_deg:
            self.max_angle_deg = smoothed_angle
        rom_deg = self.max_angle_deg - self.min_angle_deg

        # 3. Signed Angular Velocity: omega = (theta_current - theta_previous) / (t_current - t_previous)
        raw_velocity = 0.0
        if (
            self._prev_angle is not None
            and self._prev_ts_ms is not None
            and timestamp_ms > self._prev_ts_ms
        ):
            dt_s = (timestamp_ms - self._prev_ts_ms) / 1000.0
            if 0.005 <= dt_s <= 1.5:
                delta_angle = smoothed_angle - self._prev_angle
                if abs(delta_angle) >= 0.3:
                    raw_velocity = max(-720.0, min(720.0, delta_angle / dt_s))

        self._smoothed_velocity = (
            self._velocity_alpha * raw_velocity
            + (1.0 - self._velocity_alpha) * self._smoothed_velocity
        )
        if self._smoothed_velocity != self._smoothed_velocity:
            self._smoothed_velocity = 0.0
        self._prev_angle = smoothed_angle
        self._prev_ts_ms = timestamp_ms

        # 4. Compensatory Movement (trunk stability relative to valid baseline)
        if (
            self._is_visible(hip)
            and self._is_visible(opp_shoulder)
            and self._is_visible(opp_hip)
        ):
            comp = self._evaluate_compensatory(
                shoulder, opp_shoulder, hip, opp_hip
            )
        else:
            self._comp_streak = 0
            comp = CompensatoryMovementStatus(
                detected=False,
                reliable=False,
                types=[],
                messages=[],
            )

        form_ok, form_msg = self._validate_exercise_form(smoothed_secondary)

        # 5 & 6. Movement Duration + 5-State Repetition Count State Machine
        excursion = self.compute_directional_excursion(smoothed_angle)
        completed_rep: CompletedRepetition | None = None
        live_duration_s = self._last_completed_duration_s
        feedback_message: str | None = form_msg if not form_ok else None

        if self.phase == RepetitionPhase.COMPLETED:
            self.phase = RepetitionPhase.START_POSITION

        if self.phase == RepetitionPhase.START_POSITION:
            if excursion > self._move_hysteresis:
                self.phase = RepetitionPhase.MOVING
                self._move_start_ts_ms = timestamp_ms
                self._last_motion_ts_ms = timestamp_ms
                self._last_motion_angle = smoothed_angle
                self._rep_min_angle = smoothed_angle
                self._rep_max_angle = smoothed_angle
                self._peak_excursion = excursion
                self._rep_comp_types = set(comp.types)
                self._rep_valid_for_exercise = form_ok
                self._rep_invalid_reason = form_msg if not form_ok else None
                live_duration_s = 0.0
        else:
            if self._rep_min_angle is None or smoothed_angle < self._rep_min_angle:
                self._rep_min_angle = smoothed_angle
            if self._rep_max_angle is None or smoothed_angle > self._rep_max_angle:
                self._rep_max_angle = smoothed_angle
            self._peak_excursion = max(self._peak_excursion, excursion)
            self._rep_comp_types.update(comp.types)

            if not form_ok:
                self._rep_valid_for_exercise = False
                self._rep_invalid_reason = form_msg

            if (
                self._last_motion_angle is None
                or abs(smoothed_angle - self._last_motion_angle) >= 2.0
            ):
                self._last_motion_angle = smoothed_angle
                self._last_motion_ts_ms = timestamp_ms

            if self._move_start_ts_ms is not None and timestamp_ms >= self._move_start_ts_ms:
                live_duration_s = (timestamp_ms - self._move_start_ts_ms) / 1000.0

            if (
                self.phase == RepetitionPhase.MOVING
                and excursion >= self._target_excursion * 0.70
            ):
                self.phase = RepetitionPhase.TARGET_POSITION
            elif (
                self.phase == RepetitionPhase.TARGET_POSITION
                and excursion < self._peak_excursion - 8.0
            ):
                self.phase = RepetitionPhase.RETURNING

            # Check stall timeout -> Incomplete repetition
            stalled = (
                self._last_motion_ts_ms is not None
                and (timestamp_ms - self._last_motion_ts_ms) / 1000.0
                >= self._stall_timeout_s
            )
            if stalled:
                feedback_message = "Hareket tamamlanmadı (bekleme süresi aşıldı)."
                self.phase = RepetitionPhase.START_POSITION
                self._reset_active_rep()
            elif excursion <= self._start_tolerance:
                duration_valid = (
                    self._min_duration_s <= live_duration_s <= self._max_duration_s
                )
                if (
                    self.phase
                    in (
                        RepetitionPhase.TARGET_POSITION,
                        RepetitionPhase.RETURNING,
                    )
                    and duration_valid
                ):
                    self.repetition_count += 1
                    self._last_completed_duration_s = live_duration_s
                    rep_min = self._rep_min_angle or smoothed_angle
                    rep_max = self._rep_max_angle or smoothed_angle
                    rep_rom = round(rep_max - rep_min, 2)
                    issues = sorted(self._rep_comp_types)
                    if rep_rom < self._target_excursion:
                        issues.append(f"Yetersiz ROM ({rep_rom:.1f}° < {self._target_excursion:.1f}°)")
                    if not self._rep_valid_for_exercise and self._rep_invalid_reason:
                        issues.append(self._rep_invalid_reason)
                        feedback_message = self._rep_invalid_reason
                    rep_class = "Incorrect" if issues else "Correct"
                    completed_rep = CompletedRepetition(
                        rep_number=self.repetition_count,
                        duration_s=round(live_duration_s, 2),
                        min_angle_deg=round(rep_min, 2),
                        max_angle_deg=round(rep_max, 2),
                        rom_deg=rep_rom,
                        compensatory_types=issues,
                        classification=rep_class,
                        feedback=feedback_message,
                    )
                    self.completed_repetitions.append(completed_rep)
                    self.phase = RepetitionPhase.COMPLETED
                else:
                    if self.phase == RepetitionPhase.MOVING:
                        feedback_message = "Hareket tamamlanmadı (yetersiz hareket açıklığı)."
                    self.phase = RepetitionPhase.START_POSITION
                self._reset_active_rep()

        reported_velocity = (
            0.0 if abs(self._smoothed_velocity) < 5.0 else round(self._smoothed_velocity, 2)
        )

        return FeatureExtractionResult(
            timestamp_ms=timestamp_ms,
            joint_angle_deg=round(smoothed_angle, 2),
            raw_joint_angle_deg=round(raw_angle, 2),
            min_angle_deg=round(self.min_angle_deg, 2),
            max_angle_deg=round(self.max_angle_deg, 2),
            rom_deg=round(rom_deg, 2),
            angular_velocity_deg_s=reported_velocity,
            angular_speed_deg_s=round(abs(reported_velocity), 2),
            movement_duration_s=round(live_duration_s, 2),
            last_completed_duration_s=round(self._last_completed_duration_s, 2),
            compensatory=comp,
            repetition_count=self.repetition_count,
            repetition_phase=self.phase,
            completed_repetition=completed_rep,
            exercise_match=form_ok and self._rep_valid_for_exercise,
            feedback_message=feedback_message,
        )

    def _evaluate_compensatory(
        self,
        shoulder: Landmark2D,
        opp_shoulder: Landmark2D,
        hip: Landmark2D,
        opp_hip: Landmark2D,
    ) -> CompensatoryMovementStatus:
        if self.baseline is not None and not self.baseline.posture_reliable:
            return CompensatoryMovementStatus(
                detected=False,
                reliable=False,
                types=[],
                messages=["Telafi edici hareket algılama güvenilir değil (gövde kadrajı net değil)"],
            )

        sideways_deg = calculate_trunk_lean_sideways_deg(
            shoulder, opp_shoulder, hip, opp_hip, aspect_ratio=self._aspect_ratio
        )
        depth_deg = calculate_trunk_lean_depth_deg(shoulder, hip)
        elev_ratio = calculate_shoulder_elevation_ratio(shoulder, opp_shoulder, hip)

        base_side = (
            self.baseline.baseline_trunk_lean_sideways_deg
            if self.baseline is not None
            else 0.0
        )
        base_depth = (
            self.baseline.baseline_trunk_lean_depth_deg
            if self.baseline is not None
            else 0.0
        )
        base_elev = (
            self.baseline.baseline_shoulder_elevation_ratio
            if self.baseline is not None
            else 0.0
        )

        signed_side_delta = calculate_angle_difference_deg(sideways_deg, base_side)
        delta_side = abs(signed_side_delta)
        delta_depth = abs(calculate_angle_difference_deg(depth_deg, base_depth))
        delta_elev = abs(elev_ratio - base_elev)

        raw_types: list[str] = []
        raw_messages: list[str] = []

        if delta_side > self._trunk_sideways_threshold:
            raw_types.append("Gövde Yana Eğilmesi")
            if signed_side_delta > 0:
                raw_messages.append("Vücudunuz sağa eğiliyor — dik durun.")
            else:
                raw_messages.append("Vücudunuz sola eğiliyor — dik durun.")

        if delta_elev > self._shoulder_elev_threshold:
            raw_types.append("Omuz Yükselmesi")
            raw_messages.append("Omzunuzu yukarı çekmekten kaçının.")

        if raw_types:
            self._comp_streak += 1
        else:
            self._comp_streak = 0

        stable_detected = self._comp_streak >= self._comp_debounce_frames
        return CompensatoryMovementStatus(
            detected=stable_detected,
            reliable=True,
            types=raw_types if stable_detected else [],
            messages=raw_messages if stable_detected else [],
            trunk_lean_sideways_deg=round(delta_side, 2),
            trunk_lean_depth_deg=round(delta_depth, 2),
            shoulder_elevation_delta=round(delta_elev, 4),
        )
