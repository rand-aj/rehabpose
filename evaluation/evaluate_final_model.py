"""
Stage 8: Final Evaluation of the Approved Random Forest Model (exp07_bal_d15_l3)
on the Frozen 9-Subject Test Set.

- Trains a fresh RandomForestClassifier using ALL 849 training recordings (20 subjects)
  with the exact frozen hyperparameters from tuning/selected_model_config.json.
- Uses ONLY the 80 kinematic_v1 features (no metadata features).
- Evaluates ONCE on the frozen 379 test recordings (9 subjects) using threshold 0.50 on P(Incorrect).
- Outputs:
  - evaluation/final_model.joblib
  - evaluation/final_metrics.json
  - evaluation/final_confusion_matrix.png
  - evaluation/final_classification_report.txt
  - evaluation/final_evaluation_report.md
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

TRAIN_CSV = Path("data/processed/train_kinematic_v1.csv")
TEST_CSV = Path("data/processed/test_kinematic_v1.csv")
META_JSON = Path("data/processed/kinematic_v1_metadata.json")
SPLIT_JSON = Path("splits/irds_split.json")
CONFIG_JSON = Path("tuning/selected_model_config.json")
BASELINE_JSON = Path("training/baseline_metrics.json")

EVAL_DIR = Path("evaluation")


def load_dataset(csv_path: Path, feature_names: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[str]]:
    X_list, y_list, g_list, gest_list = [], [], [], []
    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames[7:] == feature_names, f"Feature column mismatch in {csv_path}"
        for row in reader:
            X_list.append([float(row[col]) for col in feature_names])
            y_list.append(int(row["Label"]))  # 1 = Correct, 2 = Incorrect
            g_list.append(row["SubjectID"])
            gest_list.append(row["GestureID"])
    X = np.asarray(X_list, dtype=np.float64)
    y = np.asarray(y_list, dtype=np.int64)
    groups = np.asarray(g_list)
    assert not np.isnan(X).any() and not np.isinf(X).any(), f"Non-finite values in {csv_path}"
    return X, y, groups, gest_list


def compute_detailed_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    cm = confusion_matrix(y_true, y_pred, labels=[1, 2])
    cc, ci = int(cm[0, 0]), int(cm[0, 1])
    ic, ii = int(cm[1, 0]), int(cm[1, 1])
    rep = classification_report(
        y_true, y_pred, labels=[1, 2], target_names=["Correct", "Incorrect"], output_dict=True, zero_division=0
    )
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_precision": float(precision_score(y_true, y_pred, average="macro", zero_division=0)),
        "macro_recall": float(recall_score(y_true, y_pred, average="macro", zero_division=0)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_true, y_pred, average="weighted", zero_division=0)),
        "correct_precision": float(rep["Correct"]["precision"]),
        "correct_recall": float(rep["Correct"]["recall"]),
        "correct_f1": float(rep["Correct"]["f1-score"]),
        "incorrect_precision": float(rep["Incorrect"]["precision"]),
        "incorrect_recall": float(rep["Incorrect"]["recall"]),
        "incorrect_f1": float(rep["Incorrect"]["f1-score"]),
        "confusion_matrix_labels": ["Correct (1)", "Incorrect (2)"],
        "confusion_matrix": cm.tolist(),
        "counts": {
            "total_samples": int(len(y_true)),
            "correctly_classified": cc + ii,
            "incorrectly_classified": ci + ic,
            "true_positives_correct_as_correct": cc,
            "false_positives_correct_as_incorrect": ci,
            "false_negatives_incorrect_as_correct": ic,
            "true_negatives_incorrect_as_incorrect": ii,
        },
    }


def save_confusion_matrix_png(cm: np.ndarray, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(5.5, 4.5), dpi=150)
    ax.imshow(cm, interpolation="nearest", cmap="Blues")
    ax.set_title("Stage 8 Final Model (exp07_bal_d15_l3, thr=0.50)\nFrozen Test Set (9 Subjects, n=379)", fontsize=10, fontweight="bold")
    labels = ["Correct (1)", "Incorrect (2)"]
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
                fontsize=13, fontweight="bold",
            )
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    EVAL_DIR.mkdir(parents=True, exist_ok=True)

    with META_JSON.open("r", encoding="utf-8") as f:
        meta = json.load(f)
    with SPLIT_JSON.open("r", encoding="utf-8") as f:
        split_info = json.load(f)
    with CONFIG_JSON.open("r", encoding="utf-8") as f:
        cfg = json.load(f)
    with BASELINE_JSON.open("r", encoding="utf-8") as f:
        baseline = json.load(f)

    assert cfg["selected_exp_id"] == "exp07_bal_d15_l3"
    threshold = float(cfg["classification_threshold_p_incorrect"])
    assert threshold == 0.50
    params = cfg["params"]
    feature_names = meta["feature_names"]
    assert len(feature_names) == 80

    X_train, y_train, groups_train, _ = load_dataset(TRAIN_CSV, feature_names)
    X_test, y_test, groups_test, test_gestures = load_dataset(TEST_CSV, feature_names)

    assert len(y_train) == 849 and set(groups_train) == set(split_info["train_subjects"])
    assert len(y_test) == 379 and set(groups_test) == set(split_info["test_subjects"])
    assert len(set(groups_train) & set(groups_test)) == 0

    # Train final model on all 849 training recordings (20 subjects)
    final_model = RandomForestClassifier(**params)
    final_model.fit(X_train, y_train)

    # Training resubstitution reference
    train_probs = final_model.predict_proba(X_train)
    inc_col = list(final_model.classes_).index(2)
    train_preds = np.where(train_probs[:, inc_col] >= threshold, 2, 1)
    train_metrics = compute_detailed_metrics(y_train, train_preds)

    # Final evaluation on frozen 9-subject test set
    test_probs = final_model.predict_proba(X_test)
    test_preds = np.where(test_probs[:, inc_col] >= threshold, 2, 1)
    test_metrics = compute_detailed_metrics(y_test, test_preds)

    # Per-gesture breakdown on test set
    per_gesture = {}
    test_gest_arr = np.asarray(test_gestures)
    for g in ["0", "1", "2", "3"]:
        mask = test_gest_arr == g
        per_gesture[g] = compute_detailed_metrics(y_test[mask], test_preds[mask])

    # Save model bundle
    joblib.dump({
        "model": final_model,
        "exp_id": cfg["selected_exp_id"],
        "params": params,
        "threshold_p_incorrect": threshold,
        "feature_names": feature_names,
        "label_mapping": {1: "Correct", 2: "Incorrect"},
        "split_reference": str(SPLIT_JSON),
    }, EVAL_DIR / "final_model.joblib")

    # Save confusion matrix PNG
    save_confusion_matrix_png(np.array(test_metrics["confusion_matrix"]), EVAL_DIR / "final_confusion_matrix.png")

    # Save classification report TXT
    cls_rep_txt = classification_report(
        y_test, test_preds, labels=[1, 2], target_names=["Correct (1)", "Incorrect (2)"], digits=4, zero_division=0
    )
    (EVAL_DIR / "final_classification_report.txt").write_text(cls_rep_txt, encoding="utf-8")

    # Save metrics JSON
    out_metrics = {
        "stage": "Stage 8 - Final Model Evaluation",
        "selected_exp_id": cfg["selected_exp_id"],
        "model_params": params,
        "threshold_p_incorrect": threshold,
        "feature_set": "kinematic_v1",
        "num_features": 80,
        "split_reference": str(SPLIT_JSON),
        "software_versions": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
            "joblib": joblib.__version__,
        },
        "train_resubstitution": train_metrics,
        "internal_5fold_cv_reference": cfg["cv_performance_summary"],
        "stage6_baseline_test_reference": baseline["frozen_test_evaluation"],
        "final_frozen_test_evaluation": test_metrics,
        "final_test_per_gesture": per_gesture,
    }
    with (EVAL_DIR / "final_metrics.json").open("w", encoding="utf-8") as f:
        json.dump(out_metrics, f, indent=2)

    # Save final_evaluation_report.md
    tm = test_metrics
    cnt = tm["counts"]
    cv_ref = cfg["cv_performance_summary"]
    b_ref = baseline["frozen_test_evaluation"]
    report_md = f"""# Stage 8 Final Evaluation Report — `exp07_bal_d15_l3`

Model artifact: [final_model.joblib](file:///c:/Users/rand/Desktop/rehabpose/evaluation/final_model.joblib)  
Metrics JSON: [final_metrics.json](file:///c:/Users/rand/Desktop/rehabpose/evaluation/final_metrics.json)  
Classification Report: [final_classification_report.txt](file:///c:/Users/rand/Desktop/rehabpose/evaluation/final_classification_report.txt)  
Confusion Matrix: [final_confusion_matrix.png](file:///c:/Users/rand/Desktop/rehabpose/evaluation/final_confusion_matrix.png)

## 1. Frozen Model & Methodological Disclosure

- **Selected Configuration**: `exp07_bal_d15_l3` (`n_estimators=200, max_depth=15, min_samples_split=2, min_samples_leaf=3, max_features="sqrt", class_weight="balanced", random_state=42, n_jobs=-1`), decision threshold `0.50` on `P(Incorrect)`.
- **Features**: `80` `kinematic_v1` features (IntelliRehabDS Kinect 3D only; no MediaPipe 2D data; no metadata features).
- **Disclosure**: The Stage 6 unweighted baseline was previously evaluated once on this frozen 9-subject test set. Stage 7 hyperparameter tuning and threshold verification used **only** the 20 training subjects (`n=849`). The frozen 9-subject test set (`n=379`) was not used to select the final model or threshold.

## 2. Final Frozen Test Set Results (`n = 379`, 9 Test Subjects)

| Metric | Train Resubstitution (`n=849`) | Internal 5-Fold CV (`n=849`) | Stage 6 Baseline Test (`n=379`) | **Stage 8 Final Test (`n=379`)** |
|---|---:|---:|---:|---:|
| **Accuracy** | {train_metrics['accuracy']:.4f} | {cv_ref['oof_accuracy']:.4f} | {b_ref['accuracy']:.4f} | **{tm['accuracy']:.4f}** |
| **Macro Precision** | {train_metrics['macro_precision']:.4f} | {cv_ref['oof_macro_precision']:.4f} | {b_ref['macro_precision']:.4f} | **{tm['macro_precision']:.4f}** |
| **Macro Recall** | {train_metrics['macro_recall']:.4f} | {cv_ref['oof_macro_recall']:.4f} | {b_ref['macro_recall']:.4f} | **{tm['macro_recall']:.4f}** |
| **Macro-F1** | {train_metrics['macro_f1']:.4f} | {cv_ref['oof_macro_f1']:.4f} | {b_ref['macro_f1']:.4f} | **{tm['macro_f1']:.4f}** |
| **Weighted-F1** | {train_metrics['weighted_f1']:.4f} | — | — | **{tm['weighted_f1']:.4f}** |
| **Correct (`1`) Precision / Recall / F1** | {train_metrics['correct_precision']:.4f} / {train_metrics['correct_recall']:.4f} / {train_metrics['correct_f1']:.4f} | Recall: {cv_ref['oof_correct_recall']:.4f} | Recall: {b_ref['correct_recall']:.4f} | **{tm['correct_precision']:.4f} / {tm['correct_recall']:.4f} / {tm['correct_f1']:.4f}** |
| **Incorrect (`2`) Precision / Recall / F1** | {train_metrics['incorrect_precision']:.4f} / {train_metrics['incorrect_recall']:.4f} / {train_metrics['incorrect_f1']:.4f} | Recall: {cv_ref['oof_incorrect_recall']:.4f} | Recall: {b_ref['incorrect_recall']:.4f} | **{tm['incorrect_precision']:.4f} / {tm['incorrect_recall']:.4f} / {tm['incorrect_f1']:.4f}** |

### Confusion Matrix Breakdown (`[[Correct→Correct, Correct→Incorrect], [Incorrect→Correct, Incorrect→Incorrect]]`)
- **Matrix**: `{tm['confusion_matrix']}`
- **Correctly classified**: `{cnt['correctly_classified']}` / `{cnt['total_samples']}` (`{cnt['true_positives_correct_as_correct']}` Correct→Correct + `{cnt['true_negatives_incorrect_as_incorrect']}` Incorrect→Incorrect)
- **Incorrectly classified**: `{cnt['incorrectly_classified']}` / `{cnt['total_samples']}`
  - **False Positives (Correct → Incorrect)**: `{cnt['false_positives_correct_as_incorrect']}`
  - **False Negatives (Incorrect → Correct)**: `{cnt['false_negatives_incorrect_as_correct']}`

## 3. Scientific Limitations & Scope

1. **Cohort/Class Confounding**: `338` of `340` eligible Incorrect recordings belong to the `2xx` cohort. Subject-based splitting prevents direct subject-identity leakage across train and test, but does not eliminate cohort/class confounding.
2. **Non-Clinical Scope**: These metrics represent technical classification performance on IntelliRehabDS Kinect 3D data only, not clinical validation, medical diagnosis, or treatment effectiveness.
"""
    (EVAL_DIR / "final_evaluation_report.md").write_text(report_md, encoding="utf-8")

    print("=== STAGE 8 FINAL TEST EVALUATION COMPLETE ===")
    print(f"Test (n=379): Acc={tm['accuracy']:.4f}, Macro-F1={tm['macro_f1']:.4f}, "
          f"Correct-Rec={tm['correct_recall']:.4f}, Incorrect-Rec={tm['incorrect_recall']:.4f}")
    print(f"Confusion Matrix [[CC, CI], [IC, II]]: {tm['confusion_matrix']}")


if __name__ == "__main__":
    main()
