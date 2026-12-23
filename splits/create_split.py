"""
Stage 3: Create fixed, reproducible subject-based 20/9 train/test split.
Excludes Subject 202 (approved in Stage 2/3) and stratifies by cohort (1xx, 2xx, 3xx)
and class balance using a fixed random seed (42).
"""

import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

MANIFEST_PATH = Path("data/filtered_dataset_manifest.csv")
SPLITS_DIR = Path("splits")
EXCLUDED_SUBJECTS = {
    "202": "Only 1 usable target recording remains after Label=3 (Exceptional) filtering; belongs only to Gesture 3 with 0 Correct recordings and 0 recordings in Gestures 0, 1, 2."
}
RANDOM_SEED = 42


def load_eligible_records() -> list[dict]:
    records = []
    with MANIFEST_PATH.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["SubjectID"] in EXCLUDED_SUBJECTS:
                continue
            records.append(row)
    return records


def eval_split(test_set: set[str], records: list[dict]) -> tuple[float, dict]:
    train_recs = [r for r in records if r["SubjectID"] not in test_set]
    test_recs = [r for r in records if r["SubjectID"] in test_set]

    tr_c = sum(1 for r in train_recs if r["Label"] == "1")
    tr_i = sum(1 for r in train_recs if r["Label"] == "2")
    te_c = sum(1 for r in test_recs if r["Label"] == "1")
    te_i = sum(1 for r in test_recs if r["Label"] == "2")

    global_inc_rate = (tr_i + te_i) / len(records)
    tr_inc_rate = tr_i / len(train_recs)
    te_inc_rate = te_i / len(test_recs)

    # Check gesture x class presence in both splits
    tr_gc = Counter((r["GestureID"], r["Label"]) for r in train_recs)
    te_gc = Counter((r["GestureID"], r["Label"]) for r in test_recs)
    missing_gc = 0
    for g in ["0", "1", "2", "3"]:
        for lbl in ["1", "2"]:
            if tr_gc[(g, lbl)] == 0:
                missing_gc += 1
            if te_gc[(g, lbl)] == 0:
                missing_gc += 1

    # Penalize missing gesture-class cells heavily, then minimize class-rate deviation & size deviation from 31%
    te_rec_ratio = len(test_recs) / len(records)
    score = (
        missing_gc * 100.0
        + abs(tr_inc_rate - global_inc_rate) * 10.0
        + abs(te_inc_rate - global_inc_rate) * 10.0
        + abs(te_rec_ratio - (9.0 / 29.0)) * 2.0
    )
    stats = {
        "train_total": len(train_recs),
        "train_correct": tr_c,
        "train_incorrect": tr_i,
        "train_incorrect_pct": round(100.0 * tr_inc_rate, 2),
        "test_total": len(test_recs),
        "test_correct": te_c,
        "test_incorrect": te_i,
        "test_incorrect_pct": round(100.0 * te_inc_rate, 2),
        "missing_gc": missing_gc,
    }
    return score, stats


def main() -> None:
    SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    records = load_eligible_records()
    assert len(records) == 1228, f"Expected 1228 eligible records, got {len(records)}"

    subjects = sorted(set(r["SubjectID"] for r in records), key=int)
    assert len(subjects) == 29, f"Expected 29 subjects, got {len(subjects)}"

    c1 = [s for s in subjects if s.startswith("1")]
    c2 = [s for s in subjects if s.startswith("2")]
    c3 = [s for s in subjects if s.startswith("3")]

    rng = random.Random(RANDOM_SEED)
    best_score = float("inf")
    best_test = None
    best_stats = None

    # Deterministic seeded search over cohort-stratified 20/9 splits (5/2 from 1xx, 10/5 from 2xx, 5/2 from 3xx)
    for _ in range(5000):
        te = set(rng.sample(c1, 2) + rng.sample(c2, 5) + rng.sample(c3, 2))
        sc, st = eval_split(te, records)
        if sc < best_score:
            best_score = sc
            best_test = sorted(te, key=int)
            best_stats = st

    test_set = set(best_test)
    train_subjects = sorted([s for s in subjects if s not in test_set], key=int)
    test_subjects = best_test

    train_recs = [r for r in records if r["SubjectID"] not in test_set]
    test_recs = [r for r in records if r["SubjectID"] in test_set]

    # Write train_manifest.csv and test_manifest.csv
    fieldnames = list(records[0].keys())
    for fname, subset in [("train_manifest.csv", train_recs), ("test_manifest.csv", test_recs)]:
        with (SPLITS_DIR / fname).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(subset)

    def summarize_subset(subset: list[dict]) -> dict:
        by_class = Counter(r["Label"] for r in subset)
        by_gesture = defaultdict(lambda: {"Correct_1": 0, "Incorrect_2": 0, "Total": 0})
        by_posture = defaultdict(lambda: {"Correct_1": 0, "Incorrect_2": 0, "Total": 0})
        for r in subset:
            g = r["GestureID"]
            p = r["Posture"]
            lbl_key = "Correct_1" if r["Label"] == "1" else "Incorrect_2"
            by_gesture[g][lbl_key] += 1
            by_gesture[g]["Total"] += 1
            by_posture[p][lbl_key] += 1
            by_posture[p]["Total"] += 1
        return {
            "total_recordings": len(subset),
            "class_distribution": {"Correct_1": by_class["1"], "Incorrect_2": by_class["2"]},
            "gesture_distribution": {g: by_gesture[g] for g in ["0", "1", "2", "3"]},
            "posture_distribution": {p: by_posture[p] for p in sorted(by_posture.keys())},
        }

    split_obj = {
        "dataset": "IntelliRehabDS (Simplified)",
        "target_gestures": {
            "0": "Elbow Flexion Left",
            "1": "Elbow Flexion Right",
            "2": "Shoulder Flexion Left",
            "3": "Shoulder Flexion Right",
        },
        "label_mapping": {"1": "Correct", "2": "Incorrect"},
        "excluded_labels": ["3"],
        "excluded_subjects": EXCLUDED_SUBJECTS,
        "random_seed": RANDOM_SEED,
        "split_method": "Cohort-stratified (1xx: 5/2, 2xx: 10/5, 3xx: 5/2) subject-level 20/9 split selected with fixed seed 42 to preserve global Correct/Incorrect ratio and ensure all 4 gestures x 2 classes appear in both splits.",
        "train_subjects": train_subjects,
        "test_subjects": test_subjects,
        "summary": {
            "total_eligible_subjects": 29,
            "train_subjects_count": len(train_subjects),
            "test_subjects_count": len(test_subjects),
            "subject_overlap_count": len(set(train_subjects) & set(test_subjects)),
            "total_eligible_recordings": len(records),
            "train": summarize_subset(train_recs),
            "test": summarize_subset(test_recs),
        },
    }

    with (SPLITS_DIR / "irds_split.json").open("w", encoding="utf-8") as f:
        json.dump(split_obj, f, indent=2)

    print("Created splits/irds_split.json")
    print("Train subjects (20):", train_subjects)
    print("Test subjects (9):", test_subjects)
    print("Stats:", best_stats)


if __name__ == "__main__":
    main()
