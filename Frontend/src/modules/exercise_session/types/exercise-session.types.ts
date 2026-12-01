import { ExerciseId, EvaluationMode } from "@/modules/exercise_selection";

export type RepetitionStatus = "Correct" | "Incorrect" | "Incomplete";

export interface RepetitionData {
  repNumber: number;
  status: RepetitionStatus;
  achievedROM: number;
  targetROM: number;
  durationSeconds: number;
  compensatoryMovements: string[];
  feedbackMessage: string;
  timestamp: string;
}

export interface SessionSummaryData {
  sessionId: string;
  exerciseId: ExerciseId;
  exerciseName: string;
  evaluationMode: EvaluationMode;
  targetROM: number;
  totalRepetitions: number;
  correctRepetitions: number;
  incorrectRepetitions: number;
  incompleteRepetitions: number;
  averageROM: number;
  durationSeconds: number;
  accuracyRate: number;
  repetitions: RepetitionData[];
  date: string;
}
