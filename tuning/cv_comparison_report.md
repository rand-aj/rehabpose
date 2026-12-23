# Stage 7 — Internal Cross-Validation Comparison Report

All 18 experiments were evaluated **strictly on the 20 training subjects (`n = 849`)** using 5-fold `StratifiedGroupKFold` (`0` subject overlap per fold). The 9-subject frozen test set was **never loaded or evaluated**.

Full table: [hyperparameter_experiments.csv](file:///c:/Users/rand/Desktop/rehabpose/tuning/hyperparameter_experiments.csv)  
Raw JSON: [tuning_results.json](file:///c:/Users/rand/Desktop/rehabpose/tuning/tuning_results.json)

## 1. Top Configurations vs. Stage 6 Baseline

| Experiment ID | `class_weight` | `max_depth` | `min_leaf` | OOF Acc | OOF Macro-F1 | Fold Macro-F1 (Mean ± Std) | OOF Correct Rec | OOF Incorrect Rec |
|---|---|---|---|---:|---:|---:|---:|---:|
| `exp01_baseline_unweighted` | `None` | `None` | `1` | 0.8622 | 0.7966 | 0.8017 ± 0.1046 | 0.9886 | 0.5319 |
| `exp02_balanced` | `balanced` | `None` | `1` | 0.8869 | **0.8425** | **0.8400 ± 0.0737** | 0.9805 | 0.6426 |
| **`exp07_bal_d15_l3` (Selected)** | `balanced` | `15` | `3` | 0.8857 | **0.8422** | 0.8364 ± **0.0720** | 0.9756 | **0.6511** |
| `exp05_bal_d10_l3` | `balanced` | `10` | `3` | 0.8846 | 0.8403 | 0.8356 ± 0.0710 | 0.9756 | 0.6468 |
| `exp09_bal_d8_l3` | `balanced` | `8` | `3` | 0.8822 | 0.8381 | 0.8309 ± 0.0714 | 0.9707 | 0.6511 |
| `exp04_bal_d10_l1` | `balanced` | `10` | `1` | 0.8822 | 0.8359 | 0.8323 ± 0.0772 | 0.9772 | 0.6340 |
| `exp03_balanced_subsample` | `balanced_subsample` | `None` | `1` | 0.8634 | 0.8003 | 0.8000 ± 0.0937 | 0.9853 | 0.5447 |
| `exp13_unw_d10_l3` | `None` | `10` | `3` | 0.8551 | 0.7871 | 0.7922 ± 0.1092 | 0.9821 | 0.5234 |

## 2. OOF Probability Threshold Analysis (`P(Incorrect)`)

Evaluated on OOF predicted probabilities of the top-ranked CV model (`20` training subjects only):

| Threshold `P(Incorrect)` | OOF Accuracy | OOF Macro-F1 | Correct Recall | Incorrect Recall | Confusion Matrix `[[CC, CI], [IC, II]]` |
|---:|---:|---:|---:|---:|---|
| `0.35` | 0.8634 | 0.8336 | 0.8893 | 0.7957 | `[[546, 68], [48, 187]]` |
| `0.40` | 0.8728 | 0.8372 | 0.9267 | 0.7319 | `[[569, 45], [63, 172]]` |
| `0.45` | 0.8846 | 0.8445 | 0.9625 | 0.6809 | `[[591, 23], [75, 160]]` |
| **`0.50` (Default)** | **0.8893** | **0.8463** | **0.9805** | **0.6511** | `[[602, 12], [82, 153]]` |
| `0.55` | 0.8728 | 0.8183 | 0.9821 | 0.5872 | `[[603, 11], [97, 138]]` |
