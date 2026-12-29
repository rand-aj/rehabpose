"""
Stage 3: Independent validation script for the fixed subject-based 20/9 split.
Verifies subject counts, zero overlap, exact recording coverage (1,228),
exclusion of Subject 202, and prints per-split class and gesture distributions.
"""

import csv
import json
from collections import Counter
from pathlib import Path

MANIFEST_PATH = Path("data/filtered_dataset_manifest.csv")
SPLIT_PATH = Path("splits/irds_split.json")
TRAIN_MANIFEST = Path("splits/train_manifest.csv")
TEST_MANIFEST = Path("splits/test_manifest.csv")


def main() -> None:
    with SPLIT_PATH.open("r", encoding="utf-8") as f:
        split = json.load(f)

    train_subjs = set(split["train_subjects"])
    test_subjs = set(split["test_subjects"])
    excluded_subjs = set(split["excluded_subjects"].keys())

    assert len(train_subjs) == 20, f"Expected 20 train subjects, got {len(train_subjs)}"
    assert len(test_subjs) == 9, f"Expected 9 test subjects, got {len(test_subjs)}"
    assert len(train_subjs & test_subjs) == 0, f"Subject overlap detected: {train_subjs & test_subjs}"
    assert "202" in excluded_subjs and "202" not in train_subjs and "202" not in test_subjs, "Subject 202 must be excluded"

    with MANIFEST_PATH.open("r", encoding="utf-8") as f:
        all_manifest = [r for r in csv.DictReader(f) if r["SubjectID"] not in excluded_subjs]

    with TRAIN_MANIFEST.open("r", encoding="utf-8") as f:
        train_rows = list(csv.DictReader(f))
    with TEST_MANIFEST.open("r", encoding="utf-8") as f:
        test_rows = list(csv.DictReader(f))

    # Verify all train_rows belong to train_subjs and test_rows belong to test_subjs
    assert all(r["SubjectID"] in train_subjs for r in train_rows), "Non-train subject in train_manifest"
    assert all(r["SubjectID"] in test_subjs for r in test_rows), "Non-test subject in test_manifest"

    # Verify exact 1-to-1 coverage of all 1,228 eligible recordings
    all_files = [r["Filename"] for r in all_manifest]
    train_files = [r["Filename"] for r in train_rows]
    test_files = [r["Filename"] for r in test_rows]

    assert len(all_files) == 1228, f"Expected 1228 eligible files, got {len(all_files)}"
    assert len(train_files) == len(set(train_files)), "Duplicate recordings in train_manifest"
    assert len(test_files) == len(set(test_files)), "Duplicate recordings in test_manifest"
    assert len(set(train_files) & set(test_files)) == 0, "Recording overlap between train and test"
    assert set(train_files) | set(test_files) == set(all_files), "Assigned recordings do not match eligible manifest"

    print("ALL SPLIT VALIDATION CHECKS PASSED!")
    print(f"Train Subjects ({len(train_subjs)}): {sorted(train_subjs, key=int)}")
    print(f"Test Subjects  ({len(test_subjs)}): {sorted(test_subjs, key=int)}")
    print(f"Excluded       ({len(excluded_subjs)}): {sorted(excluded_subjs, key=int)}")
    print(f"Total Eligible Recordings: {len(all_files)} (Train: {len(train_rows)}, Test: {len(test_rows)})")

    for name, rows in [("TRAIN", train_rows), ("TEST", test_rows)]:
        c = Counter(r["Label"] for r in rows)
        print(f"\n--- {name} SET ---")
        print(f"Class counts: Correct(1)={c['1']}, Incorrect(2)={c['2']}, Total={len(rows)}")
        for g in ["0", "1", "2", "3"]:
            g_rows = [r for r in rows if r["GestureID"] == g]
            gc = Counter(r["Label"] for r in g_rows)
            print(f"  Gesture {g}: Correct={gc['1']}, Incorrect={gc['2']}, Total={len(g_rows)}")


if __name__ == "__main__":
    main()
