"""Core constants for REHABPOSE backend."""

MIN_LANDMARK_VISIBILITY = 0.65

TARGET_MIN_FPS = 24.0
TARGET_MAX_LATENCY_MS = 40.0
TARGET_REPETITION_MAE = 0.15
TARGET_ANGLE_MAE_DEG = 5.0
TARGET_RF_MACRO_F1 = 0.82

SUPPORTED_EXERCISES = ("elbow_flexion", "shoulder_flexion")
EVALUATION_MODES = ("fixed", "personalized")
CLASS_LABELS = ("Correct", "Incorrect", "Incomplete")
ML_CLASS_LABELS = ("Correct", "Incorrect")

# MediaPipe Pose 33-landmark indices used for upper-limb exercises
LANDMARK_INDICES = {
    "left_shoulder": 11,
    "right_shoulder": 12,
    "left_elbow": 13,
    "right_elbow": 14,
    "left_wrist": 15,
    "right_wrist": 16,
    "left_hip": 23,
    "right_hip": 24,
}


def detect_active_side(landmarks_by_index: dict) -> str:
    """Auto-detect which arm is more visible from landmark visibility scores.

    Compares average visibility of (shoulder + elbow + wrist) for each side
    and returns 'right' or 'left' — whichever is more visible.
    Falls back to 'right' when neither side has landmarks.
    """
    right_indices = [
        LANDMARK_INDICES["right_shoulder"],
        LANDMARK_INDICES["right_elbow"],
        LANDMARK_INDICES["right_wrist"],
    ]
    left_indices = [
        LANDMARK_INDICES["left_shoulder"],
        LANDMARK_INDICES["left_elbow"],
        LANDMARK_INDICES["left_wrist"],
    ]

    def avg_vis(indices: list) -> float:
        scores = [
            landmarks_by_index[i].visibility if i in landmarks_by_index else 0.0
            for i in indices
        ]
        return sum(scores) / len(indices) if indices else 0.0

    right_score = avg_vis(right_indices)
    left_score = avg_vis(left_indices)
    return "left" if left_score > right_score else "right"
