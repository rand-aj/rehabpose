import type { CameraQualityReport } from "../../camera/types/camera.types";

export type RepetitionPhase =
  | "START_POSITION"
  | "MOVING"
  | "TARGET_POSITION"
  | "RETURNING"
  | "COMPLETED";

export interface LandmarkPoint {
  index: number;
  x: number;
  y: number;
  z: number;
  visibility: number;
}

export interface CompensatoryMovementStatus {
  detected: boolean;
  reliable: boolean;
  types: string[];
  messages: string[];
  trunk_lean_sideways_deg: number;
  trunk_lean_depth_deg: number;
  shoulder_elevation_delta: number;
}

export interface CompletedRepetition {
  rep_number: number;
  duration_s: number;
  min_angle_deg: number;
  max_angle_deg: number;
  rom_deg: number;
  compensatory_types: string[];
}

export interface FeatureExtractionResult {
  timestamp_ms: number;
  joint_angle_deg: number;
  raw_joint_angle_deg: number;
  min_angle_deg: number;
  max_angle_deg: number;
  rom_deg: number;
  angular_velocity_deg_s: number;
  angular_speed_deg_s?: number;
  movement_duration_s: number;
  last_completed_duration_s: number;
  compensatory: CompensatoryMovementStatus;
  repetition_count: number;
  repetition_phase: RepetitionPhase;
  completed_repetition: CompletedRepetition | null;
  exercise_match?: boolean;
  feedback_message?: string | null;
}

export interface LiveSessionFrame {
  status: "calibrating" | "active" | "tracking_lost";
  visibility_ok: boolean;
  pose_detected: boolean;
  calibrated: boolean;
  calibration_frames_collected: number;
  calibration_frames_required: number;
  warning_message?: string;
  missing_landmarks?: string[];
  camera_quality?: CameraQualityReport;
  latency_ms: number;
  landmarks?: LandmarkPoint[];
  features?: FeatureExtractionResult;
  detected_side?: "right" | "left" | "unknown";
  error?: string;
  calibration_mode?: CalibrationMode;
  target_rom_deg?: number;
}

export type ExerciseId = "elbow_flexion" | "shoulder_flexion";
export type Side = "right" | "left";
export type CalibrationMode = "fixed" | "personalized";

export interface SessionInfo {
  session_id: string;
  exercise_id: ExerciseId;
  side?: Side;
  detected_side?: string;
  calibration_mode: CalibrationMode;
  target_rom_deg: number;
  physiotherapist_approved: boolean;
  status: string;
  calibrated: boolean;
  calibration_frames_collected: number;
  calibration_frames_required: number;
  repetition_count: number;
}
