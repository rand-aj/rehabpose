export type CameraStatus =
  | "idle"
  | "requesting"
  | "active"
  | "error"
  | "stopped";

export interface CameraDevice {
  deviceId: string;
  label: string;
}

export interface StreamMetrics {
  fps: number;
  latencyMs: number;
  landmarkVisibility: number;
  isTrackingValid: boolean;
}

export interface CameraSettings {
  width: number;
  height: number;
  facingMode: "user" | "environment";
  deviceId?: string;
}
