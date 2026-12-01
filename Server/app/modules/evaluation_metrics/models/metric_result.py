from pydantic import BaseModel


class ClassificationMetricsRequest(BaseModel):
    """Ground truth and predicted class labels."""

    y_true: list[str]
    y_pred: list[str]
    labels: list[str] | None = None


class ClassificationMetrics(BaseModel):
    """Classification metrics and confusion matrix."""

    accuracy: float
    macro_precision: float
    macro_recall: float
    macro_f1: float
    labels: list[str]
    confusion_matrix: list[list[int]]


class MAERequest(BaseModel):
    """Reference and predicted numeric values."""

    y_true: list[float]
    y_pred: list[float]


class MAEResult(BaseModel):
    """Mean Absolute Error result."""

    mae: float
    count: int


class PerformanceMetrics(BaseModel):
    """Real-time CPU processing speed metrics."""

    fps: float
    avg_latency_ms: float
    max_latency_ms: float
