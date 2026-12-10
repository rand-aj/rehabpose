import type {
  CalibrationMode,
  ExerciseId,
  LiveSessionFrame,
  SessionInfo,
} from "../types/exercise-session.types";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000/api";
const WS_URL =
  process.env.NEXT_PUBLIC_WS_URL ?? "ws://127.0.0.1:8000/ws";

/** Create a new session on the backend. Side is auto-detected by the backend. */
export async function createSession(
  exerciseId: ExerciseId,
  options?: {
    calibrationMode?: CalibrationMode;
    personalizedTargetRomDeg?: number;
    physiotherapistApproved?: boolean;
  }
): Promise<SessionInfo> {
  const mode = options?.calibrationMode ?? "fixed";
  const res = await fetch(`${API_URL}/sessions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      exercise_id: exerciseId,
      calibration_mode: mode,
      personalized_target_rom_deg:
        mode === "personalized" ? options?.personalizedTargetRomDeg ?? null : null,
      physiotherapist_approved:
        mode === "personalized" ? Boolean(options?.physiotherapistApproved) : false,
    }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? `Oturum oluşturulamadı (${res.status})`);
  }
  return res.json();
}

/** End an existing session. */
export async function endSession(sessionId: string): Promise<SessionInfo> {
  const res = await fetch(`${API_URL}/sessions/${sessionId}/end`, {
    method: "POST",
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? `Oturum sonlandırılamadı (${res.status})`);
  }
  return res.json();
}

/** Open a WebSocket for a session and return the socket. */
export function connectWebSocket(
  sessionId: string,
  onMessage: (frame: LiveSessionFrame) => void,
  onClose?: () => void
): WebSocket {
  const ws = new WebSocket(`${WS_URL}/session/${sessionId}`);

  ws.onmessage = (event) => {
    try {
      const data: LiveSessionFrame = JSON.parse(event.data as string);
      onMessage(data);
    } catch {
      // ignore malformed frames
    }
  };

  ws.onclose = () => {
    onClose?.();
  };

  ws.onerror = (err) => {
    console.error("WebSocket error", err);
  };

  return ws;
}

/** Send pre-extracted landmarks (from client-side MediaPipe) over WebSocket. */
export function sendLandmarks(
  ws: WebSocket,
  landmarks: Array<{
    index: number;
    x: number;
    y: number;
    z: number;
    visibility: number;
  }>,
  timestamp_ms: number
): void {
  if (ws.readyState !== WebSocket.OPEN) return;
  ws.send(
    JSON.stringify({
      type: "landmarks",
      landmarks,
      timestamp_ms,
    })
  );
}

/** Capture a single frame from a video element and return base64 JPEG. */
export function captureFrameBase64(
  video: HTMLVideoElement,
  canvas: HTMLCanvasElement,
  quality = 0.6
): string {
  const ctx = canvas.getContext("2d");
  if (!ctx) return "";
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  ctx.drawImage(video, 0, 0);
  return canvas.toDataURL("image/jpeg", quality).split(",")[1] ?? "";
}

/** Send a base64-encoded frame over WebSocket. */
export function sendFrame(
  ws: WebSocket,
  image_base64: string,
  timestamp_ms: number
): void {
  if (ws.readyState !== WebSocket.OPEN) return;
  ws.send(
    JSON.stringify({
      type: "frame",
      image_base64,
      timestamp_ms,
    })
  );
}
