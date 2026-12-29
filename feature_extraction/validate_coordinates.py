"""
Stage 4: Coordinate, Tracking State, and Bone-Vector Integrity Validation
across the 1,228 eligible recordings (train_manifest.csv + test_manifest.csv).
Does not use labels for feature selection or evaluate any model.
"""

import csv
import json
import math
import re
from collections import Counter
from pathlib import Path

RAW_DIR = Path("models/random_forest/SkeletonData/SkeletonData/RawData")
SIMP_DIR = Path("models/random_forest/SkeletonData/SkeletonData/Simplified")
TRAIN_MANIFEST = Path("splits/train_manifest.csv")
TEST_MANIFEST = Path("splits/test_manifest.csv")

RAW_TUPLE_RE = re.compile(r"\(([^()]+)\)")

JOINT_NAMES = [
    "SpineBase", "SpineMid", "Neck", "Head",
    "ShoulderLeft", "ElbowLeft", "WristLeft", "HandLeft",
    "ShoulderRight", "ElbowRight", "WristRight", "HandRight",
    "HipLeft", "KneeLeft", "AnkleLeft", "FootLeft",
    "HipRight", "KneeRight", "AnkleRight", "FootRight",
    "SpineShoulder", "HandTipLeft", "ThumbLeft", "HandTipRight", "ThumbRight"
]


def norm3(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def main() -> None:
    rows = []
    for p in [TRAIN_MANIFEST, TEST_MANIFEST]:
        with p.open("r", encoding="utf-8") as f:
            rows.extend(list(csv.DictReader(f)))

    assert len(rows) == 1228

    zero_xyz_count = 0
    zero_z_count = 0
    total_joint_frames = 0
    zero_bone_events = Counter()
    tracking_by_joint = Counter()
    not_tracked_details = []

    # Train-only coordinate convention checks
    train_dx_shoulders = []
    train_dy_head_spine = []

    for r in rows:
        fname = r["Filename"]
        is_train = r["SubjectID"] in {
            "101", "104", "105", "106", "107", "203", "204", "205", "206", "207",
            "209", "210", "212", "213", "217", "301", "303", "304", "305", "306"
        }

        simp_lines = [ln for ln in (SIMP_DIR / fname).read_text(encoding="utf-8").splitlines() if ln.strip()]
        for ln in simp_lines:
            nums = [float(x) for x in ln.split(",")]
            pts = [(nums[3 * j], nums[3 * j + 1], nums[3 * j + 2]) for j in range(25)]
            for j, (x, y, z) in enumerate(pts):
                total_joint_frames += 1
                if x == 0.0 and y == 0.0 and z == 0.0:
                    zero_xyz_count += 1
                if z == 0.0:
                    zero_z_count += 1

            # Check key bone lengths for angle stability
            if norm3(pts[4], pts[5]) < 1e-6: zero_bone_events["ShoulderLeft-ElbowLeft"] += 1
            if norm3(pts[5], pts[6]) < 1e-6: zero_bone_events["ElbowLeft-WristLeft"] += 1
            if norm3(pts[8], pts[9]) < 1e-6: zero_bone_events["ShoulderRight-ElbowRight"] += 1
            if norm3(pts[9], pts[10]) < 1e-6: zero_bone_events["ElbowRight-WristRight"] += 1
            if norm3(pts[0], pts[20]) < 1e-6: zero_bone_events["SpineBase-SpineShoulder"] += 1
            if norm3(pts[4], pts[12]) < 1e-6: zero_bone_events["ShoulderLeft-HipLeft"] += 1
            if norm3(pts[8], pts[16]) < 1e-6: zero_bone_events["ShoulderRight-HipRight"] += 1

            if is_train:
                train_dx_shoulders.append(pts[8][0] - pts[4][0])  # ShoulderRight.X - ShoulderLeft.X
                train_dy_head_spine.append(pts[3][1] - pts[0][1])  # Head.Y - SpineBase.Y

        # Check RawData tracking states for eligible recordings
        raw_lines = [ln for ln in (RAW_DIR / fname).read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("Version")]
        for fidx, rln in enumerate(raw_lines):
            for j, t in enumerate(RAW_TUPLE_RE.findall(rln)):
                parts = t.split(",")
                state = parts[1]
                tracking_by_joint[state] += 1
                if state == "NotTracked":
                    not_tracked_details.append((fname, fidx, parts[0]))

    report = {
        "eligible_recordings_checked": len(rows),
        "total_joint_frames": total_joint_frames,
        "exact_zero_xyz_count": zero_xyz_count,
        "zero_z_count": zero_z_count,
        "zero_bone_events": dict(zero_bone_events),
        "raw_tracking_states": dict(tracking_by_joint),
        "not_tracked_details": not_tracked_details,
        "train_shoulder_right_minus_left_x_mean": sum(train_dx_shoulders) / len(train_dx_shoulders),
        "train_shoulder_right_minus_left_x_min": min(train_dx_shoulders),
        "train_head_minus_spinebase_y_mean": sum(train_dy_head_spine) / len(train_dy_head_spine),
        "train_head_minus_spinebase_y_min": min(train_dy_head_spine),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
