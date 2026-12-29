"""
Stage 1: IntelliRehabDS Dataset Inventory and Data Quality Audit.
Inspects the original RawData and Simplified skeleton files directly without
making assumptions from prior experiments or derived files.
"""

import csv
import hashlib
import json
import math
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

RAW_DIR = Path("models/random_forest/SkeletonData/SkeletonData/RawData")
SIMP_DIR = Path("models/random_forest/SkeletonData/SkeletonData/Simplified")
OUT_DIR = Path("dataset_audit")

RAW_TUPLE_RE = re.compile(r"\(([^()]+)\)")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_filename(name: str) -> dict:
    stem = name[:-4]
    parts = stem.split("_")
    return {
        "filename": name,
        "subject_id": parts[0],
        "session_id": parts[1],
        "gesture_id": parts[2],
        "rep_id": parts[3],
        "label": parts[4],
        "posture": parts[5],
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    raw_all = sorted(p.name for p in RAW_DIR.iterdir() if p.is_file())
    simp_all = sorted(p.name for p in SIMP_DIR.iterdir() if p.is_file())

    raw_txt = [f for f in raw_all if f.endswith(".txt")]
    simp_txt = [f for f in simp_all if f.endswith(".txt")]
    non_txt_raw = [f for f in raw_all if not f.endswith(".txt")]
    non_txt_simp = [f for f in simp_all if not f.endswith(".txt")]

    assert raw_txt == simp_txt, "Mismatch between RawData and Simplified .txt files"

    records = []
    empty_simp_files = []
    empty_raw_files = []
    invalid_numeric_files = []
    nan_inf_files = []
    col_count_anomalies = []
    raw_version_headers = Counter()
    raw_frame_count_mismatches = []
    joint_orders_observed = set()
    tracking_states = Counter()
    raw_vs_simp_max_diff = 0.0
    raw_vs_simp_checked = 0

    simp_hashes = defaultdict(list)
    raw_hashes = defaultdict(list)

    # Coordinate stats (sample/aggregate across all Simplified frames)
    x_min, x_max = float("inf"), float("-inf")
    y_min, y_max = float("inf"), float("-inf")
    z_min, z_max = float("inf"), float("-inf")
    total_frames_simp = 0
    total_frames_raw = 0

    # To verify coordinate convention (e.g., Head vs SpineBase Y)
    head_y_minus_spinebase_y = []

    for fname in simp_txt:
        meta = parse_filename(fname)
        simp_path = SIMP_DIR / fname
        raw_path = RAW_DIR / fname

        simp_hashes[sha256_file(simp_path)].append(fname)
        raw_hashes[sha256_file(raw_path)].append(fname)

        # --- Inspect Simplified ---
        simp_lines = simp_path.read_text(encoding="utf-8", errors="replace").splitlines()
        simp_lines_nonempty = [ln for ln in simp_lines if ln.strip() != ""]
        n_frames_simp = len(simp_lines_nonempty)
        if n_frames_simp == 0:
            empty_simp_files.append(fname)

        file_col_counts = set()
        file_has_non_numeric = False
        file_has_nan_inf = False

        for line_idx, ln in enumerate(simp_lines_nonempty):
            vals = ln.split(",")
            file_col_counts.add(len(vals))
            if len(vals) != 75:
                continue
            try:
                nums = [float(v) for v in vals]
            except ValueError:
                file_has_non_numeric = True
                continue
            if any(math.isnan(v) or math.isinf(v) for v in nums):
                file_has_nan_inf = True
                continue
            for j in range(25):
                x, y, z = nums[3 * j], nums[3 * j + 1], nums[3 * j + 2]
                if x < x_min:
                    x_min = x
                if x > x_max:
                    x_max = x
                if y < y_min:
                    y_min = y
                if y > y_max:
                    y_max = y
                if z < z_min:
                    z_min = z
                if z > z_max:
                    z_max = z
            # Joint 0 (SpineBase) Y vs Joint 3 (Head) Y
            head_y_minus_spinebase_y.append(nums[3 * 3 + 1] - nums[0 * 3 + 1])

        if file_col_counts and file_col_counts != {75}:
            col_count_anomalies.append((fname, sorted(file_col_counts)))
        if file_has_non_numeric:
            invalid_numeric_files.append(fname)
        if file_has_nan_inf:
            nan_inf_files.append(fname)

        total_frames_simp += n_frames_simp

        # --- Inspect RawData ---
        raw_lines = raw_path.read_text(encoding="utf-8", errors="replace").splitlines()
        raw_lines_nonempty = [ln for ln in raw_lines if ln.strip() != ""]
        if len(raw_lines_nonempty) == 0:
            empty_raw_files.append(fname)
            n_frames_raw = 0
        else:
            raw_version_headers[raw_lines_nonempty[0].strip()] += 1
            data_lines = raw_lines_nonempty[1:]
            n_frames_raw = len(data_lines)
            for frame_idx, rln in enumerate(data_lines):
                tuples = RAW_TUPLE_RE.findall(rln)
                joint_names = []
                raw_xyz_flat = []
                for t in tuples:
                    parts = t.split(",")
                    joint_names.append(parts[0])
                    tracking_states[parts[1]] += 1
                    raw_xyz_flat.extend([float(parts[2]), float(parts[3]), float(parts[4])])
                joint_orders_observed.add(tuple(joint_names))

                # Spot-check RawData vs Simplified XYZ on first frame of every file
                if frame_idx == 0 and n_frames_simp > 0 and len(raw_xyz_flat) == 75:
                    simp_vals = [float(v) for v in simp_lines_nonempty[0].split(",")]
                    max_d = max(abs(a - b) for a, b in zip(raw_xyz_flat, simp_vals))
                    if max_d > raw_vs_simp_max_diff:
                        raw_vs_simp_max_diff = max_d
                    raw_vs_simp_checked += 1

        total_frames_raw += n_frames_raw
        if n_frames_simp != n_frames_raw:
            raw_frame_count_mismatches.append((fname, n_frames_simp, n_frames_raw))

        records.append({
            **meta,
            "frames_simp": n_frames_simp,
            "frames_raw": n_frames_raw,
            "size_simp_bytes": simp_path.stat().st_size,
            "size_raw_bytes": raw_path.stat().st_size,
        })

    # Duplicate content check
    dup_simp = [files for files in simp_hashes.values() if len(files) > 1]
    dup_raw = [files for files in raw_hashes.values() if len(files) > 1]

    # Aggregations
    subjects = sorted(set(r["subject_id"] for r in records), key=lambda x: int(x))
    gestures = sorted(set(r["gesture_id"] for r in records), key=lambda x: int(x))
    labels = sorted(set(r["label"] for r in records), key=lambda x: int(x))
    postures = sorted(set(r["posture"] for r in records))
    sessions_by_subject = defaultdict(set)
    for r in records:
        sessions_by_subject[r["subject_id"]].add(r["session_id"])

    frame_counts = [r["frames_simp"] for r in records]
    frame_counts_sorted = sorted(frame_counts)

    def pct(p: float) -> float:
        idx = int(round(p * (len(frame_counts_sorted) - 1)))
        return frame_counts_sorted[idx]

    # Subject x Class CSV
    subj_class = defaultdict(Counter)
    subj_gestures = defaultdict(set)
    subj_postures = defaultdict(set)
    for r in records:
        subj_class[r["subject_id"]][r["label"]] += 1
        subj_gestures[r["subject_id"]].add(r["gesture_id"])
        subj_postures[r["subject_id"]].add(r["posture"])

    with (OUT_DIR / "subject_class_distribution.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["SubjectID", "SessionIDs", "Postures", "NumGestures", "Label_1", "Label_2", "Label_3", "Total"])
        for s in subjects:
            c = subj_class[s]
            w.writerow([
                s,
                "|".join(sorted(sessions_by_subject[s], key=lambda x: int(x))),
                "|".join(sorted(subj_postures[s])),
                len(subj_gestures[s]),
                c["1"],
                c["2"],
                c["3"],
                sum(c.values()),
            ])

    # Gesture x Class CSV
    gest_class = defaultdict(Counter)
    for r in records:
        gest_class[r["gesture_id"]][r["label"]] += 1

    with (OUT_DIR / "gesture_class_distribution.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["GestureID", "Label_1", "Label_2", "Label_3", "Total"])
        for g in gestures:
            c = gest_class[g]
            w.writerow([g, c["1"], c["2"], c["3"], sum(c.values())])

    # Posture x Class CSV
    post_class = defaultdict(Counter)
    for r in records:
        post_class[r["posture"]][r["label"]] += 1

    with (OUT_DIR / "posture_class_distribution.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Posture", "Label_1", "Label_2", "Label_3", "Total"])
        for p in postures:
            c = post_class[p]
            w.writerow([p, c["1"], c["2"], c["3"], sum(c.values())])

    # Short recordings check (< 10 frames)
    short_recordings = [r for r in records if r["frames_simp"] < 10]

    # Inventory JSON
    inventory = {
        "dataset_root": "models/random_forest/SkeletonData/SkeletonData",
        "subdirectories": ["RawData", "Simplified"],
        "non_txt_files": {"RawData": non_txt_raw, "Simplified": non_txt_simp},
        "total_recordings": len(records),
        "total_subjects": len(subjects),
        "subject_ids": subjects,
        "gesture_ids": gestures,
        "labels": labels,
        "postures": postures,
        "total_frames_simplified": total_frames_simp,
        "total_frames_raw": total_frames_raw,
        "joints_per_frame": 25,
        "joint_order_verified_from_raw": list(next(iter(joint_orders_observed))) if len(joint_orders_observed) == 1 else [list(o) for o in joint_orders_observed],
        "num_distinct_joint_orders": len(joint_orders_observed),
        "raw_version_headers": dict(raw_version_headers),
        "raw_tracking_states": dict(tracking_states),
        "raw_vs_simp_first_frame_max_abs_diff": raw_vs_simp_max_diff,
        "raw_vs_simp_checked_files": raw_vs_simp_checked,
        "coordinate_ranges_simplified": {
            "X": [x_min, x_max],
            "Y": [y_min, y_max],
            "Z": [z_min, z_max],
        },
        "head_y_minus_spinebase_y_mean": statistics.mean(head_y_minus_spinebase_y),
        "head_y_minus_spinebase_y_min": min(head_y_minus_spinebase_y),
        "frame_count_stats": {
            "min": min(frame_counts),
            "p05": pct(0.05),
            "p25": pct(0.25),
            "median": statistics.median(frame_counts),
            "mean": round(statistics.mean(frame_counts), 2),
            "std": round(statistics.stdev(frame_counts), 2),
            "p75": pct(0.75),
            "p95": pct(0.95),
            "max": max(frame_counts),
        },
        "label_counts": dict(Counter(r["label"] for r in records)),
        "gesture_counts": {g: sum(gest_class[g].values()) for g in gestures},
        "posture_counts": {p: sum(post_class[p].values()) for p in postures},
        "quality_checks": {
            "empty_simplified_files": empty_simp_files,
            "empty_raw_files": empty_raw_files,
            "col_count_anomalies": col_count_anomalies,
            "invalid_numeric_files": invalid_numeric_files,
            "nan_inf_files": nan_inf_files,
            "raw_frame_count_mismatches": raw_frame_count_mismatches,
            "duplicate_simplified_content_groups": dup_simp,
            "duplicate_raw_content_groups": dup_raw,
            "short_recordings_lt_10_frames": [
                {"filename": r["filename"], "frames": r["frames_simp"]} for r in short_recordings
            ],
        },
    }

    with (OUT_DIR / "dataset_inventory.json").open("w", encoding="utf-8") as f:
        json.dump(inventory, f, indent=2)

    print("Audit complete.")
    print(f"Total recordings: {len(records)}, Subjects: {len(subjects)}")
    print(f"Gestures: {gestures}, Labels: {dict(inventory['label_counts'])}, Postures: {dict(inventory['posture_counts'])}")
    print(f"Distinct joint orders: {len(joint_orders_observed)}")
    print(f"Tracking states: {dict(tracking_states)}")
    print(f"Raw vs Simp max diff (frame 0): {raw_vs_simp_max_diff}")
    print(f"Frame stats: min={min(frame_counts)}, median={statistics.median(frame_counts)}, max={max(frame_counts)}")
    print(f"Empty: {len(empty_simp_files)}, Non-numeric: {len(invalid_numeric_files)}, NaN/Inf: {len(nan_inf_files)}")
    print(f"Col anomalies: {len(col_count_anomalies)}, Frame mismatches: {len(raw_frame_count_mismatches)}")
    print(f"Dup simp: {len(dup_simp)}, Dup raw: {len(dup_raw)}, Short (<10 frames): {len(short_recordings)}")


if __name__ == "__main__":
    main()
