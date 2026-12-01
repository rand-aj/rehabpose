import type { CameraQualityReport } from "../types/camera.types";
import type { LandmarkPoint } from "../../exercise_session/types/exercise-session.types";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000/api";

export async function validateCameraQuality(params: {
  exerciseId: string;
  landmarks: LandmarkPoint[];
  imageBase64?: string;
  streamKey?: string;
}): Promise<CameraQualityReport> {
  const res = await fetch(`${API_URL}/camera/validate-quality`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      exercise_id: params.exerciseId,
      landmarks: params.landmarks,
      image_base64: params.imageBase64 ?? null,
      stream_key: params.streamKey ?? "precheck",
    }),
  });
  if (!res.ok) {
    throw new Error(`Kamera kalite kontrolü başarısız (${res.status})`);
  }
  return res.json();
}
