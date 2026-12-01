from app.modules.evaluation_metrics.models.metric_result import (
    ClassificationMetrics,
    MAEResult,
    PerformanceMetrics,
)


class MetricsService:
    """Computes classification metrics, MAE, FPS, and processing latency."""

    def compute_classification_metrics(
        self,
        y_true: list[str],
        y_pred: list[str],
        labels: list[str] | None = None,
    ) -> ClassificationMetrics:
        if len(y_true) != len(y_pred) or not y_true:
            raise ValueError("y_true and y_pred must be non-empty and of equal length")

        class_labels = labels or sorted(set(y_true) | set(y_pred))
        idx = {label: i for i, label in enumerate(class_labels)}
        n = len(class_labels)
        matrix = [[0] * n for _ in range(n)]

        for t, p in zip(y_true, y_pred):
            if t in idx and p in idx:
                matrix[idx[t]][idx[p]] += 1

        correct = sum(matrix[i][i] for i in range(n))
        accuracy = correct / len(y_true)

        precisions: list[float] = []
        recalls: list[float] = []
        f1s: list[float] = []

        for i in range(n):
            tp = matrix[i][i]
            fp = sum(matrix[r][i] for r in range(n) if r != i)
            fn = sum(matrix[i][c] for c in range(n) if c != i)
            p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
            precisions.append(p)
            recalls.append(r)
            f1s.append(f1)

        return ClassificationMetrics(
            accuracy=round(accuracy, 4),
            macro_precision=round(sum(precisions) / n, 4),
            macro_recall=round(sum(recalls) / n, 4),
            macro_f1=round(sum(f1s) / n, 4),
            labels=class_labels,
            confusion_matrix=matrix,
        )

    def compute_mae(self, y_true: list[float], y_pred: list[float]) -> MAEResult:
        if len(y_true) != len(y_pred) or not y_true:
            raise ValueError("y_true and y_pred must be non-empty and of equal length")
        mae = sum(abs(t - p) for t, p in zip(y_true, y_pred)) / len(y_true)
        return MAEResult(mae=round(mae, 4), count=len(y_true))

    def compute_performance_metrics(
        self, latencies_ms: list[float]
    ) -> PerformanceMetrics:
        if not latencies_ms:
            return PerformanceMetrics(fps=0.0, avg_latency_ms=0.0, max_latency_ms=0.0)
        avg_ms = sum(latencies_ms) / len(latencies_ms)
        max_ms = max(latencies_ms)
        fps = 1000.0 / avg_ms if avg_ms > 0 else 0.0
        return PerformanceMetrics(
            fps=round(fps, 2),
            avg_latency_ms=round(avg_ms, 2),
            max_latency_ms=round(max_ms, 2),
        )
