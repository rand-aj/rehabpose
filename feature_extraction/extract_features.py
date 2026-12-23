"""
Stage 5: Deterministic Kinematic Feature Extractor (kinematic_v1, 80 features)
for IntelliRehabDS Simplified Kinect 3D skeleton recordings.

1 recording = 1 sample. Preserves original frame order without resampling,
padding, or truncation. Guards against (0, 0, 0) NotTracked joints and
zero-length bone vectors (< 1e-6).
"""

import csv
import json
import math
from pathlib import Path
import numpy as np

SIMP_DIR = Path("models/random_forest/SkeletonData/SkeletonData/Simplified")
TRAIN_MANIFEST = Path("splits/train_manifest.csv")
TEST_MANIFEST = Path("splits/test_manifest.csv")
OUT_DIR = Path("data/processed")

# Verified Kinect v2 25-joint indices
IDX = {
    "SpineBase": 0,
    "Head": 3,
    "ShoulderLeft": 4,
    "ElbowLeft": 5,
    "WristLeft": 6,
    "ShoulderRight": 8,
    "ElbowRight": 9,
    "WristRight": 10,
    "SpineShoulder": 20,
}

ANGLE_NAMES = ["elbow_left", "elbow_right", "shoulder_left", "shoulder_right"]
DIST_NAMES = ["wrist_shoulder_left", "wrist_shoulder_right", "wrist_head_left", "wrist_head_right"]
COMP_NAMES = ["trunk_inclination_deg", "trunk_lateral_lean", "trunk_ap_lean", "shoulder_height_asym"]


def build_feature_names() -> list[str]:
    names = []
    for a in ANGLE_NAMES:
        for stat in ["min", "max", "rom", "mean", "std"]:
            names.append(f"angle_{a}_{stat}")
    for d in DIST_NAMES:
        for stat in ["min", "max", "range", "mean", "std"]:
            names.append(f"dist_{d}_{stat}")
    for a in ANGLE_NAMES:
        for stat in ["mean_abs_diff", "max_abs_diff", "std_abs_diff", "mean_abs_second_diff"]:
            names.append(f"temporal_{a}_{stat}")
    for c in COMP_NAMES:
        for stat in ["min", "max", "range", "mean", "std"]:
            names.append(f"comp_{c}_{stat}")
    for g in ["0", "1", "2", "3"]:
        names.append(f"gesture_{g}")
    return names


FEATURE_NAMES = build_feature_names()
assert len(FEATURE_NAMES) == 80


def is_valid_pt(p: np.ndarray) -> bool:
    return not (p[0] == 0.0 and p[1] == 0.0 and p[2] == 0.0)


def angle_between(u: np.ndarray, v: np.ndarray) -> float | None:
    nu = float(np.linalg.norm(u))
    nv = float(np.linalg.norm(v))
    if nu < 1e-6 or nv < 1e-6:
        return None
    cos_t = float(np.dot(u, v) / (nu * nv))
    cos_t = max(-1.0, min(1.0, cos_t))
    return math.degrees(math.acos(cos_t))


def agg_5(vals: list[float]) -> list[float]:
    arr = np.asarray(vals, dtype=np.float64)
    mn = float(np.min(arr))
    mx = float(np.max(arr))
    return [mn, mx, mx - mn, float(np.mean(arr)), float(np.std(arr))]


def agg_temporal(vals: list[float]) -> list[float]:
    arr = np.asarray(vals, dtype=np.float64)
    d1 = np.abs(np.diff(arr))
    d2 = np.abs(np.diff(arr, n=2))
    return [
        float(np.mean(d1)),
        float(np.max(d1)),
        float(np.std(d1)),
        float(np.mean(d2)),
    ]


def extract_recording_features(filepath: Path, gesture_id: str) -> list[float]:
    lines = [ln for ln in filepath.read_text(encoding="utf-8").splitlines() if ln.strip()]
    frames = np.loadtxt(lines, delimiter=",", dtype=np.float64).reshape(-1, 25, 3)

    angles: dict[str, list[float]] = {k: [] for k in ANGLE_NAMES}
    dists: dict[str, list[float]] = {k: [] for k in DIST_NAMES}
    comps: dict[str, list[float]] = {k: [] for k in COMP_NAMES}

    y_axis = np.array([0.0, 1.0, 0.0], dtype=np.float64)

    for pts in frames:
        sb = pts[IDX["SpineBase"]]
        hd = pts[IDX["Head"]]
        sl = pts[IDX["ShoulderLeft"]]
        el = pts[IDX["ElbowLeft"]]
        wl = pts[IDX["WristLeft"]]
        sr = pts[IDX["ShoulderRight"]]
        er = pts[IDX["ElbowRight"]]
        wr = pts[IDX["WristRight"]]
        ss = pts[IDX["SpineShoulder"]]

        # Elbow Left
        if is_valid_pt(sl) and is_valid_pt(el) and is_valid_pt(wl):
            ang = angle_between(sl - el, wl - el)
            if ang is not None:
                angles["elbow_left"].append(ang)

        # Elbow Right
        if is_valid_pt(sr) and is_valid_pt(er) and is_valid_pt(wr):
            ang = angle_between(sr - er, wr - er)
            if ang is not None:
                angles["elbow_right"].append(ang)

        # Trunk vector (SpineShoulder - SpineBase)
        trunk_ok = is_valid_pt(sb) and is_valid_pt(ss)
        trunk_vec = ss - sb
        trunk_len = float(np.linalg.norm(trunk_vec)) if trunk_ok else 0.0
        trunk_valid = trunk_ok and trunk_len >= 1e-6

        if trunk_valid:
            # Shoulder Left & Right (upper arm vs downward trunk axis)
            if is_valid_pt(sl) and is_valid_pt(el):
                ang = angle_between(el - sl, -trunk_vec)
                if ang is not None:
                    angles["shoulder_left"].append(ang)
            if is_valid_pt(sr) and is_valid_pt(er):
                ang = angle_between(er - sr, -trunk_vec)
                if ang is not None:
                    angles["shoulder_right"].append(ang)

            # Trunk-normalized distances
            if is_valid_pt(wl) and is_valid_pt(sl):
                dists["wrist_shoulder_left"].append(float(np.linalg.norm(wl - sl)) / trunk_len)
            if is_valid_pt(wr) and is_valid_pt(sr):
                dists["wrist_shoulder_right"].append(float(np.linalg.norm(wr - sr)) / trunk_len)
            if is_valid_pt(wl) and is_valid_pt(hd):
                dists["wrist_head_left"].append(float(np.linalg.norm(wl - hd)) / trunk_len)
            if is_valid_pt(wr) and is_valid_pt(hd):
                dists["wrist_head_right"].append(float(np.linalg.norm(wr - hd)) / trunk_len)

            # Compensation indicators
            t_inc = angle_between(trunk_vec, y_axis)
            if t_inc is not None:
                comps["trunk_inclination_deg"].append(t_inc)
            comps["trunk_lateral_lean"].append(float(trunk_vec[0]) / trunk_len)
            comps["trunk_ap_lean"].append(float(trunk_vec[2]) / trunk_len)
            if is_valid_pt(sl) and is_valid_pt(sr):
                comps["shoulder_height_asym"].append(float(sl[1] - sr[1]) / trunk_len)

    # Verify minimum valid frames (>= 3 for second difference)
    for k, vals in angles.items():
        if len(vals) < 3:
            raise ValueError(f"{filepath.name}: angle {k} has only {len(vals)} valid frames")
    for k, vals in dists.items():
        if len(vals) < 1:
            raise ValueError(f"{filepath.name}: dist {k} has 0 valid frames")
    for k, vals in comps.items():
        if len(vals) < 1:
            raise ValueError(f"{filepath.name}: comp {k} has 0 valid frames")

    vec: list[float] = []
    for k in ANGLE_NAMES:
        vec.extend(agg_5(angles[k]))
    for k in DIST_NAMES:
        vec.extend(agg_5(dists[k]))
    for k in ANGLE_NAMES:
        vec.extend(agg_temporal(angles[k]))
    for k in COMP_NAMES:
        vec.extend(agg_5(comps[k]))
    for g in ["0", "1", "2", "3"]:
        vec.append(1.0 if gesture_id == g else 0.0)

    if len(vec) != 80 or any(math.isnan(x) or math.isinf(x) for x in vec):
        raise ValueError(f"{filepath.name}: invalid feature vector")
    return vec


def process_manifest(manifest_path: Path, out_csv: Path) -> int:
    with manifest_path.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    meta_cols = ["SubjectID", "GestureID", "Label", "LabelName", "Posture", "Filename", "FrameCount"]
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(meta_cols + FEATURE_NAMES)
        for r in rows:
            feats = extract_recording_features(SIMP_DIR / r["Filename"], r["GestureID"])
            w.writerow([r[c] for c in meta_cols] + [f"{v:.8f}" for v in feats])
    return len(rows)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    n_train = process_manifest(TRAIN_MANIFEST, OUT_DIR / "train_kinematic_v1.csv")
    n_test = process_manifest(TEST_MANIFEST, OUT_DIR / "test_kinematic_v1.csv")

    meta = {
        "feature_set": "kinematic_v1",
        "num_features": len(FEATURE_NAMES),
        "feature_names": FEATURE_NAMES,
        "train_samples": n_train,
        "test_samples": n_test,
        "pipeline": "IntelliRehabDS Kinect 3D (Simplified)",
        "resampling_or_padding": "None (all original valid frames used)",
    }
    with (OUT_DIR / "kinematic_v1_metadata.json").open("w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    print(f"Extracted kinematic_v1 ({len(FEATURE_NAMES)} features): train={n_train}, test={n_test}, NaN/Inf=0.")


if __name__ == "__main__":
    main()
