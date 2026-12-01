import base64
from typing import Any

from app.modules.camera.models.frame import FramePayload


class FrameReceiver:
    """Validates and decodes ephemeral incoming camera frames in memory."""

    def decode_frame(self, payload: FramePayload) -> Any | None:
        """Decode base64 image into an OpenCV BGR array if OpenCV is installed."""
        if not payload.image_base64:
            return None

        raw_b64 = payload.image_base64.split(",", 1)[-1]
        image_bytes = base64.b64decode(raw_b64)

        try:
            import cv2
            import numpy as np
        except ImportError:
            return None

        np_arr = np.frombuffer(image_bytes, dtype=np.uint8)
        return cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
