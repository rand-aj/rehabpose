export type ValidationStatus = "VALID" | "INVALID" | "NOT_MEASURABLE";

export interface CriterionResult {
  name: string;
  label: string;
  status: ValidationStatus;
  message: string;
  instruction?: string | null;
  measured_value?: number | null;
  unit?: string | null;
}

export interface CameraQualityReport {
  can_start_exercise: boolean;
  overall_status: ValidationStatus;
  summary_message: string;
  criteria: CriterionResult[];
  alerts: string[];
}
