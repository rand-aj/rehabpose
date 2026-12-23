from typing import Any

from app.modules.camera_quality_validation.models.validation_result import CriterionResult

MIN_LUX = 50.0
MAX_LUX = 1200.0
LOW_BRIGHTNESS_INDICATOR = 45.0
HIGH_BRIGHTNESS_INDICATOR = 225.0


def compute_frame_brightness(bgr_frame: Any) -> float | None:
    """Compute approximate grayscale brightness (0-255) via OpenCV (NOT Lux)."""
    if bgr_frame is None:
        return None
    try:
        import cv2
    except ImportError:
        return None
    gray = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2GRAY)
    return float(gray.mean())


def validate_lighting(
    lux: float | None = None,
    bgr_frame: Any = None,
) -> CriterionResult:
    """Validate lighting via Lux sensor if available, else approximate OpenCV brightness."""
    if lux is not None:
        if lux < MIN_LUX:
            return CriterionResult(
                name="lighting",
                label="Işık Koşulları",
                status="INVALID",
                message="Işık yetersiz. Lütfen ışığı açın veya daha aydınlık bir yere geçin.",
                instruction="Önerilen aydınlatma: 50 - 1200 Lüks.",
                measured_value=round(lux, 1),
                unit="Lux",
            )
        if lux > MAX_LUX:
            return CriterionResult(
                name="lighting",
                label="Işık Koşulları",
                status="INVALID",
                message="Işık çok güçlü. Lütfen ışık kaynağından uzaklaşın veya ışığı azaltın.",
                instruction="Önerilen aydınlatma: 50 - 1200 Lüks.",
                measured_value=round(lux, 1),
                unit="Lux",
            )
        return CriterionResult(
            name="lighting",
            label="Işık Koşulları",
            status="VALID",
            message="Işık koşulları uygun.",
            measured_value=round(lux, 1),
            unit="Lux",
        )

    brightness = compute_frame_brightness(bgr_frame)
    if brightness is None:
        return CriterionResult(
            name="lighting",
            label="Işık Koşulları",
            status="NOT_MEASURABLE",
            message="Lüks ölçer bağlı değil ve görüntü parlaklığı analiz edilemedi.",
            instruction="Odanın iyi aydınlatıldığından emin olun ve güçlü gölgelerden kaçının.",
            measured_value=None,
            unit=None,
        )

    if brightness < LOW_BRIGHTNESS_INDICATOR:
        return CriterionResult(
            name="lighting",
            label="Işık Koşulları",
            status="INVALID",
            message="Işık yetersiz (görüntü çok karanlık). Lütfen ışığı açın veya daha aydınlık bir yere geçin.",
            instruction="Parlaklık göstergesi düşük (Lux ölçümü değildir).",
            measured_value=round(brightness, 1),
            unit="brightness",
        )

    if brightness > HIGH_BRIGHTNESS_INDICATOR:
        return CriterionResult(
            name="lighting",
            label="Işık Koşulları",
            status="INVALID",
            message="Işık çok güçlü (görüntü aşırı parlak). Lütfen ışık kaynağından uzaklaşın veya ışığı azaltın.",
            instruction="Parlaklık göstergesi yüksek (Lux ölçümü değildir).",
            measured_value=round(brightness, 1),
            unit="brightness",
        )

    return CriterionResult(
        name="lighting",
        label="Işık Koşulları",
        status="VALID",
        message="Işık koşulları uygun (görüntü parlaklığı dengeli; gerçek Lux ölçümü değildir).",
        measured_value=round(brightness, 1),
        unit="brightness",
    )
