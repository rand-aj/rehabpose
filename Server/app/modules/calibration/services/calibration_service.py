from statistics import mean

from app.modules.calibration.models.calibration_data import BaselineCalibration
from app.modules.feature_extraction.services.angle_calculator import (
    calculate_elbow_angle,
    calculate_shoulder_elevation_ratio,
    calculate_shoulder_angle,
    calculate_trunk_lean_depth_deg,
    calculate_trunk_lean_sideways_deg,
)
from app.core.constants import LANDMARK_INDICES, MIN_LANDMARK_VISIBILITY
from app.modules.pose_estimation.models.landmark import Landmark2D


class CalibrationService:
    """Records initial body posture and joint angles for the current session only."""

    def __init__(self, required_stable_frames: int = 8) -> None:
        self._required_frames = required_stable_frames
        self._buffers: dict[str, list[dict[str, float]]] = {}
        self._baselines: dict[str, BaselineCalibration] = {}

    def reset(self, session_id: str) -> None:
        self._buffers.pop(session_id, None)
        self._baselines.pop(session_id, None)

    def get_baseline(self, session_id: str) -> BaselineCalibration | None:
        return self._baselines.get(session_id)

    def add_calibration_sample(
        self,
        session_id: str,
        exercise_id: str,
        side: str,
        landmarks: list[Landmark2D],
    ) -> tuple[bool, int, BaselineCalibration | None]:
        """Collect stable valid frames and finalize baseline once enough samples exist."""
        by_idx = {lm.index: lm for lm in landmarks}
        other = "left" if side == "right" else "right"

        shoulder = by_idx.get(LANDMARK_INDICES[f"{side}_shoulder"])
        elbow = by_idx.get(LANDMARK_INDICES[f"{side}_elbow"])
        wrist = by_idx.get(LANDMARK_INDICES[f"{side}_wrist"])
        hip = by_idx.get(LANDMARK_INDICES[f"{side}_hip"])
        opp_shoulder = by_idx.get(LANDMARK_INDICES[f"{other}_shoulder"])
        opp_hip = by_idx.get(LANDMARK_INDICES[f"{other}_hip"])

        def _is_vis(lm: Landmark2D | None) -> bool:
            return lm is not None and lm.visibility >= MIN_LANDMARK_VISIBILITY

        if not _is_vis(shoulder) or not _is_vis(elbow):
            buf = self._buffers.setdefault(session_id, [])
            return False, len(buf), None

        if exercise_id == "elbow_flexion":
            if not _is_vis(wrist):
                buf = self._buffers.setdefault(session_id, [])
                return False, len(buf), None
            angle = calculate_elbow_angle(shoulder, elbow, wrist)
            secondary_angle = (
                calculate_shoulder_angle(hip, shoulder, elbow)
                if _is_vis(hip)
                else 15.0
            )
        elif exercise_id == "shoulder_flexion":
            if not _is_vis(hip):
                buf = self._buffers.setdefault(session_id, [])
                return False, len(buf), None
            angle = calculate_shoulder_angle(hip, shoulder, elbow)
            secondary_angle = (
                calculate_elbow_angle(shoulder, elbow, wrist)
                if _is_vis(wrist)
                else 170.0
            )
        else:
            raise ValueError(f"Unsupported exercise: {exercise_id}")

        torso_ok = _is_vis(hip) and _is_vis(opp_shoulder) and _is_vis(opp_hip)
        trunk_side = (
            calculate_trunk_lean_sideways_deg(shoulder, opp_shoulder, hip, opp_hip)
            if torso_ok
            else 0.0
        )
        # Reject clearly tilted starting posture so reference stays valid
        if torso_ok and abs(trunk_side) > 25.0:
            buf = self._buffers.setdefault(session_id, [])
            return False, len(buf), None

        sample = {
            "angle": angle,
            "secondary_angle": secondary_angle,
            "torso_ok": 1.0 if torso_ok else 0.0,
            "trunk_side": trunk_side,
            "trunk_depth": (
                calculate_trunk_lean_depth_deg(shoulder, hip)
                if _is_vis(hip)
                else 0.0
            ),
            "shoulder_elev": (
                calculate_shoulder_elevation_ratio(shoulder, opp_shoulder, hip)
                if torso_ok
                else 0.0
            ),
        }

        buf = self._buffers.setdefault(session_id, [])
        buf.append(sample)

        if len(buf) < self._required_frames:
            return False, len(buf), None

        posture_reliable = all(s["torso_ok"] == 1.0 for s in buf)
        baseline = BaselineCalibration(
            session_id=session_id,
            exercise_id=exercise_id,
            side=side,
            calibrated=True,
            posture_reliable=posture_reliable,
            baseline_joint_angle_deg=round(mean(s["angle"] for s in buf), 2),
            baseline_secondary_angle_deg=round(mean(s["secondary_angle"] for s in buf), 2),
            baseline_trunk_lean_sideways_deg=round(
                mean(s["trunk_side"] for s in buf), 2
            ),
            baseline_trunk_lean_depth_deg=round(
                mean(s["trunk_depth"] for s in buf), 2
            ),
            baseline_shoulder_elevation_ratio=round(
                mean(s["shoulder_elev"] for s in buf), 4
            ),
            frames_used=len(buf),
        )
        self._baselines[session_id] = baseline
        self._buffers.pop(session_id, None)
        return True, baseline.frames_used, baseline
