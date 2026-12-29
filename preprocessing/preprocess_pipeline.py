"""
Stage 5: Leakage-Free Preprocessing Pipeline & Subject-Grouped CV Verification.
Fits preprocessing ONLY on training data (and separately inside each CV fold).
Does NOT touch test labels or test features for fitting, selection, or tuning,
and does NOT train any Random Forest model.
"""

import csv
import json
from collections import Counter
from pathlib import Path
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

TRAIN_CSV = Path("data/processed/train_kinematic_v1.csv")
META_JSON = Path("data/processed/kinematic_v1_metadata.json")
OUT_DIR = Path("preprocessing")


def build_preprocessing_pipeline() -> Pipeline:
    """Create a fresh, unfitted preprocessing pipeline (median imputation + standard scaling)."""
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])


def load_dataset(csv_path: Path, feature_names: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    X_rows, y_rows, groups = [], [], []
    with csv_path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            X_rows.append([float(row[col]) for col in feature_names])
            y_rows.append(int(row["Label"]))  # 1 = Correct, 2 = Incorrect
            groups.append(row["SubjectID"])
    return np.asarray(X_rows, dtype=np.float64), np.asarray(y_rows, dtype=np.int64), np.asarray(groups)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with META_JSON.open("r", encoding="utf-8") as f:
        meta = json.load(f)
    feature_names = meta["feature_names"]

    X_train, y_train, groups_train = load_dataset(TRAIN_CSV, feature_names)
    assert X_train.shape == (849, 80), f"Unexpected train shape: {X_train.shape}"
    assert set(np.unique(y_train)) == {1, 2}, f"Unexpected labels: {np.unique(y_train)}"
    assert len(np.unique(groups_train)) == 20, f"Expected 20 train subjects, got {len(np.unique(groups_train))}"

    cv = StratifiedGroupKFold(n_splits=5)
    fold_reports = []

    for fold_idx, (tr_idx, va_idx) in enumerate(cv.split(X_train, y_train, groups_train), start=1):
        tr_subjs = sorted(set(groups_train[tr_idx]), key=int)
        va_subjs = sorted(set(groups_train[va_idx]), key=int)
        overlap = set(tr_subjs) & set(va_subjs)
        assert len(overlap) == 0, f"Fold {fold_idx} subject overlap: {overlap}"

        # Fit preprocessing ONLY on fold training data, then transform fold validation data
        pipe = build_preprocessing_pipeline()
        X_tr_proc = pipe.fit_transform(X_train[tr_idx])
        X_va_proc = pipe.transform(X_train[va_idx])

        assert not np.isnan(X_tr_proc).any() and not np.isinf(X_tr_proc).any()
        assert not np.isnan(X_va_proc).any() and not np.isinf(X_va_proc).any()

        tr_counts = Counter(int(v) for v in y_train[tr_idx])
        va_counts = Counter(int(v) for v in y_train[va_idx])
        both_classes_in_val = (va_counts[1] > 0 and va_counts[2] > 0)

        fold_reports.append({
            "fold": fold_idx,
            "train_subjects_count": len(tr_subjs),
            "val_subjects_count": len(va_subjs),
            "train_subjects": tr_subjs,
            "val_subjects": va_subjs,
            "subject_overlap": 0,
            "train_samples": len(tr_idx),
            "val_samples": len(va_idx),
            "train_correct_1": tr_counts[1],
            "train_incorrect_2": tr_counts[2],
            "val_correct_1": va_counts[1],
            "val_incorrect_2": va_counts[2],
            "both_classes_in_val": both_classes_in_val,
        })

    # Also verify full-train pipeline fit (for downstream Stage 6/7 reference)
    full_pipe = build_preprocessing_pipeline()
    X_full_proc = full_pipe.fit_transform(X_train)
    assert X_full_proc.shape == (849, 80)

    out = {
        "cv_strategy": "StratifiedGroupKFold(n_splits=5)",
        "train_samples": int(X_train.shape[0]),
        "num_features": int(X_train.shape[1]),
        "train_subjects_count": 20,
        "folds": fold_reports,
        "all_folds_have_both_classes": all(f["both_classes_in_val"] for f in fold_reports),
    }
    with (OUT_DIR / "cv_folds_report.json").open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("Stage 5 preprocessing & CV verification complete.")
    print(f"All 5 folds have 0 subject overlap. Both classes in every val fold: {out['all_folds_have_both_classes']}")
    for fr in fold_reports:
        print(
            f"  Fold {fr['fold']}: val_subjs={fr['val_subjects']} | "
            f"val_n={fr['val_samples']} (C={fr['val_correct_1']}, I={fr['val_incorrect_2']})"
        )


if __name__ == "__main__":
    main()
