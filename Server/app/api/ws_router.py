from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.dependencies import session_service
from app.modules.pose_estimation.models.landmark import Landmark2D
import traceback

ws_router = APIRouter()

@ws_router.websocket("/ws/session/{session_id}")
async def websocket_session(websocket: WebSocket, session_id: str):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            try:
                # Expected format: {"type": "landmarks", "landmarks": [...], "timestamp_ms": ...}
                if data.get("type") == "landmarks":
                    raw_landmarks = data.get("landmarks", [])
                    landmarks = [Landmark2D(**lm) for lm in raw_landmarks]
                    timestamp = data.get("timestamp_ms", 0.0)
                    result = session_service.process_landmarks_direct(
                        session_id=session_id,
                        landmarks=landmarks,
                        timestamp_ms=timestamp,
                    )
                    await websocket.send_json(result)
                elif data.get("type") == "frame":
                    image_base64 = data.get("image_base64", "")
                    timestamp = data.get("timestamp_ms", 0.0)
                    result = session_service.process_frame_base64(
                        session_id=session_id,
                        image_base64=image_base64,
                        timestamp_ms=timestamp,
                    )
                    await websocket.send_json(result)
            except Exception as exc:
                # Per-frame error: log and send error response, but keep the connection alive
                traceback.print_exc()
                try:
                    await websocket.send_json({"error": str(exc), "status": "error"})
                except Exception:
                    pass
    except WebSocketDisconnect:
        # client disconnected normally
        pass
    except Exception as exc:
        # Outer error (e.g. receive_json failed) – log only
        traceback.print_exc()

