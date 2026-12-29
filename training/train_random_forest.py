"""
Stage 6: First Random Forest Baseline (kinematic_v1, 80 features).

- Uses ONLY data/processed/train_kinematic_v1.csv and data/processed/test_kinematic_v1.csv
  aligned with the frozen splits/irds_split.json (20 train / 9 test subjects).
- No StandardScaler or SimpleImputer (verified 0 NaN/Inf; Random Forest is scale-invariant).
- No hyperparameter tuning or class weighting in this first baseline.
- Evaluates 5-fold StratifiedGroupKFold on the 20 training subjects first, then fits on
  all 20 training subjects and evaluates ONCE on the 9 frozen test subjects.
"""

import csv
import json
import platform
import sys
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedGroupKFold

TRAIN_CSV = Path("data/processed/train_kinematic_v1.csv")
TEST_CSV = Path("data/processed/test_kinematic_v1.csv")
META_JSON = Path("data/processed/kinematic_v1_metadata.json")
SPLIT_JSON = Path("splits/irds_split.json")

TRAINING_DIR = Path("training")
MODELS_DIR = Path("models")

RANDOM_SEED = 42
BASELINE_PARAMS = {
    "n_estimators": 200,
    "random_state": RANDOM_SEED,
    "n_jobs": -1,
    "class_weight": None,
}


def load_csv(path: Path, feature_names: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    X_list, y_list, g_list = [], [], []
    with path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            X_list.append([float(row[col]) for col in feature_names])
            y_list.append(int(row["Label"]))  # 1=Correct, 2=Incorrect
            g_list.append(row["SubjectID"])
    X = np.asarray(X_list, dtype=np.float64)
    y = np.asarray(y_list, dtype=np.int64)
    groups = np.asarray(g_list)
    assert not np.isnan(X).any() and not np.isinf(X).any(), f"Non-finite values in {path}"
    return X, y, groups


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    cm = confusion_matrix(y_true, y_pred, labels=[1, 2])
    rep = classification_report(
        y_true, y_pred, labels=[1, 2], target_names=["Correct", "Incorrect"], output_dict=True, zero_division=0
    )
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_precision": float(precision_score(y_true, y_pred, average="macro", zero_division=0)),
        "macro_recall": float(recall_score(y_true, y_pred, average="macro", zero_division=0)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "correct_precision": float(rep["Correct"]["precision"]),
        "correct_recall": float(rep["Correct"]["recall"]),
        "correct_f1": float(rep["Correct"]["f1-score"]),
        "incorrect_precision": float(rep["Incorrect"]["precision"]),
        "incorrect_recall": float(rep["Incorrect"]["recall"]),
        "incorrect_f1": float(rep["Incorrect"]["f1-score"]),
        "confusion_matrix_labels": ["Correct (1)", "Incorrect (2)"],
        "confusion_matrix": cm.tolist(),
    }


def save_confusion_matrix_plot(cm_cv: np.ndarray, cm_test: np.ndarray, out_path: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), dpi=150)
    titles = ["Internal 5-Fold OOF CV\n(20 Train Subjects, n=849)", "Frozen Test Set\n(9 Test Subjects, n=379)"]
    labels = ["Correct (1)", "Incorrect (2)"]

    for ax, cm, title in zip(axes, [cm_cv, cm_test], titles):
        im = ax.imshow(cm, interpolation="nearest", cmap="Blues")
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(labels, fontsize=9)
        ax.set_yticklabels(labels, fontsize=9)
        ax.set_xlabel("Predicted Label", fontsize=9)
        ax.set_ylabel("True Label", fontsize=9)
        thresh = cm.max() / 2.0
        for i in range(2):
            for j in range(2):
                ax.text(
                    j, i, f"{cm[i, j]}",
                    ha="center", va="center",
                    color="white" if cm[i, j] > thresh else "black",
                    fontsize=12, fontweight="bold",
                )
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    TRAINING_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    with META_JSON.open("r", encoding="utf-8") as f:
        meta = json.load(f)
    with SPLIT_JSON.open("r", encoding="utf-8") as f:
        split_info = json.load(f)

    feature_names = meta["feature_names"]
    X_train, y_train, groups_train = load_csv(TRAIN_CSV, feature_names)
    X_test, y_test, groups_test = load_csv(TEST_CSV, feature_names)

    assert set(groups_train) == set(split_info["train_subjects"])
    assert set(groups_test) == set(split_info["test_subjects"])
    assert len(set(groups_train) & set(groups_test)) == 0

    # --- 1. Internal 5-Fold StratifiedGroupKFold on 20 Training Subjects ---
    cv = StratifiedGroupKFold(n_splits=5)
    oof_preds = np.zeros_like(y_train)
    fold_metrics = []

    for fold_idx, (tr_idx, va_idx) in enumerate(cv.split(X_train, y_train, groups_train), start=1):
        tr_subjs = set(groups_train[tr_idx])
        va_subjs = set(groups_train[va_idx])
        assert len(tr_subjs & va_subjs) == 0, f"Overlap in fold {fold_idx}"

        clf = RandomForestClassifier(**BASELINE_PARAMS)
        clf.fit(X_train[tr_idx], y_train[tr_idx])
        preds = clf.predict(X_train[va_idx])
        oof_preds[va_idx] = preds

        fm = compute_metrics(y_train[va_idx], preds)
        fm["fold"] = fold_idx
        fm["val_subjects"] = sorted(va_subjs, key=int)
        fm["val_samples"] = int(len(va_idx))
        fold_metrics.append(fm)

    cv_oof_metrics = compute_metrics(y_train, oof_preds)
    cv_summary = {
        "oof_aggregated": cv_oof_metrics,
        "fold_mean_std": {
            m: {
                "mean": float(np.mean([fm[m] for fm in fold_metrics])),
                "std": float(np.std([fm[m] for fm in fold_metrics])),
            }
            for m in [
                "accuracy", "macro_precision", "macro_recall", "macro_f1",
                "correct_recall", "incorrect_recall", "correct_f1", "incorrect_f1",
            ]
        },
        "per_fold": fold_metrics,
    }

    # --- 2. Fit Final Baseline on All 20 Training Subjects & Evaluate ONCE on 9 Test Subjects ---
    final_model = RandomForestClassifier(**BASELINE_PARAMS)
    final_model.fit(X_train, y_train)

    train_fit_preds = final_model.predict(X_train)
    train_fit_metrics = compute_metrics(y_train, train_fit_preds)

    test_preds = final_model.predict(X_test)
    test_metrics = compute_metrics(y_test, test_preds)

    # Save model artifact
    model_bundle = {
        "model": final_model,
        "feature_names": feature_names,
        "label_mapping": {1: "Correct", 2: "Incorrect"},
        "params": BASELINE_PARAMS,
        "split_reference": str(SPLIT_JSON),
        "train_subjects": split_info["train_subjects"],
        "test_subjects": split_info["test_subjects"],
    }
    joblib.dump(model_bundle, MODELS_DIR / "baseline_model.joblib")

    # Save confusion matrix PNG
    save_confusion_matrix_plot(
        np.array(cv_oof_metrics["confusion_matrix"]),
        np.array(test_metrics["confusion_matrix"]),
        TRAINING_DIR / "baseline_confusion_matrix.png",
    )

    # Save metrics JSON
    results = {
        "stage": "Stage 6 - First Random Forest Baseline",
        "feature_set": "kinematic_v1",
        "num_features": len(feature_names),
        "feature_names": feature_names,
        "preprocessing": "None (verified 0 NaN/Inf; Random Forest is scale-invariant)",
        "model_params": BASELINE_PARAMS,
        "random_seed": RANDOM_SEED,
        "split_reference": str(SPLIT_JSON),
        "software_versions": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
            "joblib": joblib.__version__,
        },
        "internal_cv_5fold_stratified_group": cv_summary,
        "train_resubstitution_reference_only": train_fit_metrics,
        "frozen_test_evaluation": test_metrics,
    }
    with (TRAINING_DIR / "baseline_metrics.json").open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("=== STAGE 6 BASELINE RESULTS ===")
    print(f"Internal 5-Fold OOF CV (n=849): Acc={cv_oof_metrics['accuracy']:.4f}, Macro-F1={cv_oof_metrics['macro_f1']:.4f}, "
          f"Correct-Rec={cv_oof_metrics['correct_recall']:.4f}, Incorrect-Rec={cv_oof_metrics['incorrect_recall']:.4f}")
    print(f"OOF Confusion Matrix [[CC, CI], [IC, II]]: {cv_oof_metrics['confusion_matrix']}")
    print(f"Frozen Test Set (n=379):        Acc={test_metrics['accuracy']:.4f}, Macro-F1={test_metrics['macro_f1']:.4f}, "
          f"Correct-Rec={test_metrics['correct_recall']:.4f}, Incorrect-Rec={test_metrics['incorrect_recall']:.4f}")
    print(f"Test Confusion Matrix [[CC, CI], [IC, II]]: {test_metrics['confusion_matrix']}")


if __name__ == "__main__":
    main()
