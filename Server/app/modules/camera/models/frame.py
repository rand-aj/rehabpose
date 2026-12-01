from pydantic import BaseModel


class FramePayload(BaseModel):
    """Incoming camera frame metadata or base64-encoded image (ephemeral, never persisted)."""

    frame_id: int
    timestamp_ms: float
    width: int | None = None
    height: int | None = None
    image_base64: str | None = None
