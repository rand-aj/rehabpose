"""
Stage 2: Target Exercise & Label Filtering Audit (Gestures 0-3, Labels 1-2).
Inspects the original Simplified dataset without modifying any raw files,
and produces all target distribution tables and filtering manifests.
"""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

SIMP_DIR = Path("models/random_forest/SkeletonData/SkeletonData/Simplified")
OUT_DIR = Path("dataset_audit")
DATA_DIR = Path("data")

TARGET_GESTURES = {
    "0": "Elbow Flexion Left",
    "1": "Elbow Flexion Right",
    "2": "Shoulder Flexion Left",
    "3": "Shoulder Flexion Right",
}

TARGET_LABELS = {
    "1": "Correct",
    "2": "Incorrect",
}


def parse_filename(name: str) -> dict:
    parts = name[:-4].split("_")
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
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    txt_files = sorted(p for p in SIMP_DIR.iterdir() if p.is_file() and p.name.endswith(".txt"))

    retained = []
    exclusions = []

    gesture_0_3_all = []

    for p in txt_files:
        meta = parse_filename(p.name)
        n_frames = sum(1 for ln in p.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip() != "")
        rec = {
            **meta,
            "frame_count": n_frames,
            "exercise_name": TARGET_GESTURES.get(meta["gesture_id"], f"NonTarget_Gesture_{meta['gesture_id']}"),
            "label_name": TARGET_LABELS.get(meta["label"], "Exceptional" if meta["label"] == "3" else f"Unknown_{meta['label']}"),
        }

        if meta["gesture_id"] not in TARGET_GESTURES:
            exclusions.append({**rec, "exclusion_reason": f"Non-target gesture (GestureID={meta['gesture_id']})"})
            continue

        gesture_0_3_all.append(rec)

        if meta["label"] not in TARGET_LABELS:
            exclusions.append({**rec, "exclusion_reason": f"Non-target label (Label={meta['label']} Exceptional)"})
            continue

        retained.append(rec)

    # Save data/filtered_dataset_manifest.csv
    with (DATA_DIR / "filtered_dataset_manifest.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["SubjectID", "SessionID", "GestureID", "ExerciseName", "RepetitionID", "Label", "LabelName", "Posture", "Filename", "FrameCount"])
        for r in retained:
            w.writerow([
                r["subject_id"], r["session_id"], r["gesture_id"], r["exercise_name"],
                r["rep_id"], r["label"], r["label_name"], r["posture"], r["filename"], r["frame_count"]
            ])

    # Save dataset_audit/filtering_exclusions.csv
    with (OUT_DIR / "filtering_exclusions.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Filename", "SubjectID", "SessionID", "GestureID", "RepetitionID", "Label", "Posture", "FrameCount", "ExclusionReason"])
        for r in exclusions:
            w.writerow([
                r["filename"], r["subject_id"], r["session_id"], r["gesture_id"],
                r["rep_id"], r["label"], r["posture"], r["frame_count"], r["exclusion_reason"]
            ])

    # Analyze subjects
    all_subjects = sorted(set(parse_filename(p.name)["subject_id"] for p in txt_files), key=int)
    retained_subjects = sorted(set(r["subject_id"] for r in retained), key=int)
    dropped_subjects = sorted(set(all_subjects) - set(retained_subjects), key=int)

    # Subject x Class
    subj_class = defaultdict(Counter)
    subj_gestures = defaultdict(set)
    subj_postures = defaultdict(set)
    for r in retained:
        subj_class[r["subject_id"]][r["label"]] += 1
        subj_gestures[r["subject_id"]].add(r["gesture_id"])
        subj_postures[r["subject_id"]].add(r["posture"])

    both_classes = []
    only_correct = []
    only_incorrect = []

    with (OUT_DIR / "target_subject_class_distribution.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["SubjectID", "Postures", "GesturesPresent", "NumGestures", "Correct_1", "Incorrect_2", "Total", "ClassBalanceType"])
        for s in retained_subjects:
            c1 = subj_class[s]["1"]
            c2 = subj_class[s]["2"]
            if c1 > 0 and c2 > 0:
                btype = "Both"
                both_classes.append(s)
            elif c1 > 0:
                btype = "Correct_Only"
                only_correct.append(s)
            else:
                btype = "Incorrect_Only"
                only_incorrect.append(s)
            w.writerow([
                s,
                "|".join(sorted(subj_postures[s])),
                "|".join(sorted(subj_gestures[s], key=int)),
                len(subj_gestures[s]),
                c1,
                c2,
                c1 + c2,
                btype,
            ])

    # Gesture x Class
    gest_class = defaultdict(Counter)
    for r in retained:
        gest_class[r["gesture_id"]][r["label"]] += 1

    with (OUT_DIR / "target_gesture_class_distribution.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["GestureID", "ExerciseName", "Correct_1", "Incorrect_2", "Total", "Incorrect_Pct"])
        for g in sorted(TARGET_GESTURES.keys(), key=int):
            c1 = gest_class[g]["1"]
            c2 = gest_class[g]["2"]
            tot = c1 + c2
            pct = round(100.0 * c2 / tot, 2) if tot > 0 else 0.0
            w.writerow([g, TARGET_GESTURES[g], c1, c2, tot, pct])

    # Subject x Gesture x Label
    sgl = defaultdict(Counter)
    for r in retained:
        sgl[(r["subject_id"], r["gesture_id"])][r["label"]] += 1

    with (OUT_DIR / "target_subject_gesture_label_distribution.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["SubjectID", "GestureID", "ExerciseName", "Correct_1", "Incorrect_2", "Total"])
        for s in retained_subjects:
            for g in sorted(TARGET_GESTURES.keys(), key=int):
                c1 = sgl[(s, g)]["1"]
                c2 = sgl[(s, g)]["2"]
                if c1 + c2 > 0:
                    w.writerow([s, g, TARGET_GESTURES[g], c1, c2, c1 + c2])

    # Posture x Label
    post_class = defaultdict(Counter)
    for r in retained:
        post_class[r["posture"]][r["label"]] += 1

    # Summary JSON
    excl_counts = Counter(r["exclusion_reason"] for r in exclusions)
    summary = {
        "total_original_recordings": len(txt_files),
        "gesture_0_3_before_label_filter": len(gesture_0_3_all),
        "total_retained_recordings": len(retained),
        "total_excluded_recordings": len(exclusions),
        "exclusion_breakdown": dict(excl_counts),
        "original_subjects": len(all_subjects),
        "retained_subjects_count": len(retained_subjects),
        "retained_subject_ids": retained_subjects,
        "dropped_subjects": dropped_subjects,
        "overall_class_distribution": {
            "Correct_1": sum(1 for r in retained if r["label"] == "1"),
            "Incorrect_2": sum(1 for r in retained if r["label"] == "2"),
        },
        "gesture_distribution": {
            g: {
                "name": TARGET_GESTURES[g],
                "Correct_1": gest_class[g]["1"],
                "Incorrect_2": gest_class[g]["2"],
                "Total": gest_class[g]["1"] + gest_class[g]["2"],
            }
            for g in sorted(TARGET_GESTURES.keys(), key=int)
        },
        "posture_distribution": {
            p: {"Correct_1": post_class[p]["1"], "Incorrect_2": post_class[p]["2"], "Total": post_class[p]["1"] + post_class[p]["2"]}
            for p in sorted(post_class.keys())
        },
        "subject_class_groups": {
            "both_classes_count": len(both_classes),
            "both_classes_subjects": both_classes,
            "correct_only_count": len(only_correct),
            "correct_only_subjects": only_correct,
            "incorrect_only_count": len(only_incorrect),
            "incorrect_only_subjects": only_incorrect,
        },
    }

    with (OUT_DIR / "target_dataset_inventory.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("Stage 2 filtering audit complete.")
    print(f"Original: {len(txt_files)} | Gestures 0-3 raw: {len(gesture_0_3_all)} | Retained (Labels 1,2): {len(retained)} | Excluded: {len(exclusions)}")
    print(f"Retained subjects: {len(retained_subjects)} | Dropped subjects: {dropped_subjects}")
    print(f"Overall classes: Correct={summary['overall_class_distribution']['Correct_1']}, Incorrect={summary['overall_class_distribution']['Incorrect_2']}")
    print(f"Subjects with Both={len(both_classes)}, Correct_Only={len(only_correct)}, Incorrect_Only={len(only_incorrect)}")
    for g in sorted(TARGET_GESTURES.keys(), key=int):
        gd = summary["gesture_distribution"][g]
        print(f"  Gesture {g} ({gd['name']}): Correct={gd['Correct_1']}, Incorrect={gd['Incorrect_2']}, Total={gd['Total']}")


if __name__ == "__main__":
    main()
