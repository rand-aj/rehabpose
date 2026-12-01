import { ExerciseId } from "@/modules/exercise_selection";

export type CalibrationPhase =
  | "ready"
  | "countdown"
  | "measuring"
  | "review"
  | "approved";

export interface PersonalizedCalibrationProfile {
  exerciseId: ExerciseId;
  exerciseName: string;
  measuredMaxROM: number;
  minAngle: number;
  maxAngle: number;
  standardTargetROM: number;
  approvedTargetROM: number;
  approvedByTherapist: boolean;
  therapistNotes?: string;
  timestamp: string;
}
