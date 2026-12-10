export interface CompletedRepetitionResult {
  rep_number: number;
  duration_s: number;
  min_angle_deg: number;
  max_angle_deg: number;
  rom_deg: number;
  compensatory_types: string[];
  classification: string;
  feedback?: string | null;
}

export interface SessionResultData {
  session_id: string;
  exercise_id: string;
  calibration_mode: "fixed" | "personalized";
  target_rom_deg: number;
  physiotherapist_approved: boolean;
  total_repetitions: number;
  average_rom_deg: number;
  average_duration_s: number;
  total_frames: number;
  visibility_warnings_count: number;
  low_visibility_rejection_rate_pct: number;
  repetitions: CompletedRepetitionResult[];
}
