export type ExerciseId = "elbow_flexion" | "shoulder_flexion";

export type EvaluationMode = "fixed" | "personalized";

export interface Exercise {
  id: ExerciseId;
  name: string;
  turkishName: string;
  description: string;
  targetJoint: string;
  targetLandmarks: string[];
  standardTargetROM: number;
  recommendedReps: number;
  difficulty: "Başlangıç" | "Orta" | "İleri";
  instructions: string[];
  keyRules: string[];
}
