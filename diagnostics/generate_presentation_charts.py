"""
Generates 4 clean, presentation-ready PNG charts in results/plots/ directly from
verified project artifacts (no retraining, no model changes).
"""

import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

PLOTS_DIR = Path("results/plots")
PLOTS_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["figure.dpi"] = 160
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False


def main() -> None:
    baseline = json.loads(Path("training/baseline_metrics.json").read_text(encoding="utf-8"))
    final_m = json.loads(Path("evaluation/final_metrics.json").read_text(encoding="utf-8"))
    loso = json.loads(Path("diagnostics/within_2xx_logo_cv.json").read_text(encoding="utf-8"))
    bundle = joblib.load("evaluation/final_model.joblib")
    clf = bundle["model"]
    feat_names = bundle["feature_names"]

    # --- Chart 1: Cohort & Class Distribution (Why 2xx is the Real Test) ---
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    cohorts = ["1xx (Healthy)\n7 Subjects", "2xx (Patients)\n15 Subjects", "3xx (Healthy)\n7 Subjects"]
    c_counts = [313, 275, 300]
    i_counts = [2, 338, 0]
    x = np.arange(3)
    ax.bar(x - 0.18, c_counts, width=0.35, label="Correct (1)", color="#2b8a3e")
    ax.bar(x + 0.18, i_counts, width=0.35, label="Incorrect (2)", color="#c92a2a")
    ax.set_xticks(x)
    ax.set_xticklabels(cohorts, fontsize=10, fontweight="bold")
    ax.set_ylabel("Number of Recordings", fontsize=10)
    ax.set_ylim(0, 390)
    ax.set_title("1. Dataset Cohort Distribution (1,228 Recordings, 29 Subjects)\n338 of 340 Incorrect Recordings Come from Cohort 2xx", fontsize=11, fontweight="bold")
    ax.legend(frameon=False, fontsize=10)
    for idx in range(3):
        ax.text(idx - 0.18, c_counts[idx] + 8, str(c_counts[idx]), ha="center", fontweight="bold", fontsize=9.5)
        ax.text(idx + 0.18, i_counts[idx] + 8, str(i_counts[idx]), ha="center", fontweight="bold", fontsize=9.5)
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "1_dataset_cohort_distribution.png", bbox_inches="tight")
    plt.close(fig)

    # --- Chart 2: Clear Model Progression & Realistic Within-2xx Benchmark ---
    b_cv = baseline["internal_cv_5fold_stratified_group"]["oof_aggregated"]
    t_cv = final_m["internal_5fold_cv_reference"]
    rf_loso = loso["logo_cv_random_forest_exp07"]
    ci = loso["loso_15subj_bootstrap_95ci"]
    f_te = final_m["final_frozen_test_evaluation"]

    labels = [
        "Stage 6 Baseline\n(5-Fold CV, n=849)",
        "Stage 7 Tuned RF\n(5-Fold CV, n=849)",
        "PRIMARY: Within-2xx\nLOSO CV (15 Patients, n=613)",
        "Secondary: Full Test\n(9 Subjs, incl. 1xx/3xx)",
    ]
    acc = [100 * b_cv["accuracy"], 100 * t_cv["oof_accuracy"], 100 * rf_loso["accuracy"], 100 * f_te["accuracy"]]
    f1 = [100 * b_cv["macro_f1"], 100 * t_cv["oof_macro_f1"], 100 * rf_loso["macro_f1"], 100 * f_te["macro_f1"]]
    irec = [100 * b_cv["incorrect_recall"], 100 * t_cv["oof_incorrect_recall"], 100 * rf_loso["incorrect_recall"], 100 * f_te["incorrect_recall"]]

    fig, ax = plt.subplots(figsize=(11.5, 5.0))
    x = np.arange(4)
    w = 0.25
    ax.bar(x - w, acc, width=w, label="Accuracy (%)", color="#1c7ed6")
    ax.bar(x, f1, width=w, label="Macro-F1 (%)", color="#0ca678")
    ax.bar(x + w, irec, width=w, label="Incorrect Recall (%)", color="#e8590c")

    # Add 95% CI error bars on Primary Within-2xx LOSO CV (index 2)
    acc_err = [[acc[2] - 100 * ci["rf_accuracy_95ci"][0]], [100 * ci["rf_accuracy_95ci"][1] - acc[2]]]
    f1_err = [[f1[2] - 100 * ci["rf_macro_f1_95ci"][0]], [100 * ci["rf_macro_f1_95ci"][1] - f1[2]]]
    ir_err = [[irec[2] - 100 * ci["rf_incorrect_recall_95ci"][0]], [100 * ci["rf_incorrect_recall_95ci"][1] - irec[2]]]
    ax.errorbar([2 - w], [acc[2]], yerr=acc_err, fmt="none", ecolor="black", capsize=4, linewidth=1.5)
    ax.errorbar([2], [f1[2]], yerr=f1_err, fmt="none", ecolor="black", capsize=4, linewidth=1.5)
    ax.errorbar([2 + w], [irec[2]], yerr=ir_err, fmt="none", ecolor="black", capsize=4, linewidth=1.5)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.5, fontweight="bold")
    ax.set_ylim(0, 112)
    ax.set_ylabel("Score (%)", fontsize=10)
    ax.set_title("2. Model Performance Summary (with 95% Bootstrap CI on Primary Within-2xx LOSO)", fontsize=11, fontweight="bold")
    ax.legend(frameon=False, ncol=3, loc="upper left")

    for i in range(4):
        off = 5.5 if i == 2 else 1.8
        ax.text(i - w, acc[i] + (9 if i == 2 else off), f"{acc[i]:.1f}%", ha="center", fontsize=8.5, fontweight="bold")
        ax.text(i, f1[i] + (9 if i == 2 else off), f"{f1[i]:.1f}%", ha="center", fontsize=8.5, fontweight="bold")
        ax.text(i + w, irec[i] + (13 if i == 2 else off), f"{irec[i]:.1f}%", ha="center", fontsize=8.5, fontweight="bold")

    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "2_model_performance_summary.png", bbox_inches="tight")
    plt.close(fig)

    # --- Chart 3: Within-2xx Confusion Matrix + RF vs Logistic Regression ---
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    cm = np.array(rf_loso["confusion_matrix"])
    axes[0].imshow(cm, cmap="Blues")
    axes[0].set_title("3A. Within-2xx LOSO Confusion Matrix\n(15 Patients, n=613)", fontsize=10.5, fontweight="bold")
    axes[0].set_xticks([0, 1])
    axes[0].set_yticks([0, 1])
    axes[0].set_xticklabels(["Predicted Correct", "Predicted Incorrect"], fontsize=9)
    axes[0].set_yticklabels(["True Correct (275)", "True Incorrect (338)"], fontsize=9)
    cell_labels = [
        [f"{cm[0,0]}\n(Correctly Detected)", f"{cm[0,1]}\n(False Alarm)"],
        [f"{cm[1,0]}\n(Missed Error)", f"{cm[1,1]}\n(Error Detected)"],
    ]
    for i in range(2):
        for j in range(2):
            axes[0].text(j, i, cell_labels[i][j], ha="center", va="center", fontsize=10, fontweight="bold",
                         color="white" if cm[i, j] > cm.max() / 2 else "black")

    lr_loso = loso["logo_cv_logistic_regression_scaled"]
    metrics_names = ["Accuracy", "Macro-F1", "Correct\nRecall", "Incorrect\nRecall", "PR-AUC\n(Incorrect)"]
    rf_vals = [100 * rf_loso["accuracy"], 100 * rf_loso["macro_f1"], 100 * rf_loso["correct_recall"], 100 * rf_loso["incorrect_recall"], 100 * rf_loso["pr_auc_incorrect"]]
    lr_vals = [100 * lr_loso["accuracy"], 100 * lr_loso["macro_f1"], 100 * lr_loso["correct_recall"], 100 * lr_loso["incorrect_recall"], 100 * lr_loso["pr_auc_incorrect"]]
    mx = np.arange(5)
    axes[1].bar(mx - 0.18, rf_vals, width=0.35, label="Random Forest (exp07)", color="#1c7ed6")
    axes[1].bar(mx + 0.18, lr_vals, width=0.35, label="Logistic Regression (Balanced)", color="#868e96")
    axes[1].set_xticks(mx)
    axes[1].set_xticklabels(metrics_names, fontsize=9)
    axes[1].set_ylim(0, 105)
    axes[1].set_ylabel("Score (%)")
    axes[1].set_title("3B. Within-2xx LOSO: Random Forest vs. Logistic Regression\n(Differences Not Statistically Significant)", fontsize=10.5, fontweight="bold")
    axes[1].legend(frameon=False, loc="lower right")
    for i in range(5):
        axes[1].text(i - 0.18, rf_vals[i] + 1.5, f"{rf_vals[i]:.1f}", ha="center", fontsize=8)
        axes[1].text(i + 0.18, lr_vals[i] + 1.5, f"{lr_vals[i]:.1f}", ha="center", fontsize=8)

    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "3_within_2xx_cm_and_rf_vs_lr.png", bbox_inches="tight")
    plt.close(fig)

    # --- Chart 4: Top 12 Kinematic Features (Saved Model) ---
    imp = clf.feature_importances_
    top12 = np.argsort(imp)[::-1][:12]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    y_pos = np.arange(12)[::-1]
    ax.barh(y_pos, imp[top12], color="#1c7ed6")
    ax.set_yticks(y_pos)
    ax.set_yticklabels([feat_names[i] for i in top12], fontsize=9.5)
    ax.set_xlabel("Gini Importance (Model Split Usage)")
    ax.set_title("4. Top 12 Kinematic Features Used by the Trained Random Forest\n(Dominated by Joint Angles, Wrist-Head Excursion, and Trunk Lean)", fontsize=10.5, fontweight="bold")
    for pos, idx in zip(y_pos, top12):
        ax.text(imp[idx] + 0.0008, pos, f"{imp[idx]:.3f}", va="center", fontsize=8.5)
    ax.set_xlim(0, max(imp[top12]) * 1.15)
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "4_top12_kinematic_features.png", bbox_inches="tight")
    plt.close(fig)

    print("Generated 4 presentation charts in results/plots/")


if __name__ == "__main__":
    main()
