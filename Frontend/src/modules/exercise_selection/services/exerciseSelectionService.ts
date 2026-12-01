import { Exercise, ExerciseId } from "../types/exercise.types";

export const SUPPORTED_EXERCISES: Exercise[] = [
  {
    id: "elbow_flexion",
    name: "Elbow Flexion & Extension",
    turkishName: "Dirsek Fleksiyonu ve Ekstansiyonu",
    description:
      "Kolun gövde yanında sabit tutularak dirsek ekleminin bükülmesi ve kontrollü bir şekilde başlangıç konumuna açılması egzersizi.",
    targetJoint: "Dirsek (Elbow)",
    targetLandmarks: ["Omuz (Shoulder)", "Dirsek (Elbow)", "Bilek (Wrist)"],
    standardTargetROM: 135,
    recommendedReps: 5,
    difficulty: "Başlangıç",
    instructions: [
      "Kameraya dönük veya hafif açıyla rahat bir pozisyonda durun.",
      "Üst kolunuzu gövdenize bitişik tutarak dirseğinizi yukarı doğru bükün.",
      "Tepe noktada kısa bir an bekleyin ve kontrollü biçimde indirin.",
    ],
    keyRules: [
      "Omuz yukarı kaldırılmamalıdır (Shoulder Elevation).",
      "Gövde öne veya yana eğilmemelidir (Trunk Compensation).",
      "Görüş açısı minimum %65 landmark güvenilirliğinde olmalıdır.",
    ],
  },
  {
    id: "shoulder_flexion",
    name: "Shoulder Flexion & Extension",
    turkishName: "Omuz Fleksiyonu ve Ekstansiyonu",
    description:
      "Kolun dirsek bükülmeden, gövde hizasından öne ve yukarı doğru kaldırılıp kontrollü biçimde geri indirilmesi egzersizi.",
    targetJoint: "Omuz (Shoulder)",
    targetLandmarks: ["Kalça (Hip)", "Omuz (Shoulder)", "Bilek (Wrist)"],
    standardTargetROM: 160,
    recommendedReps: 5,
    difficulty: "Orta",
    instructions: [
      "Kameranın tüm üst gövdenizi gördüğünden emin olun.",
      "Kolunuzu düz tutarak öne ve baş hizasına doğru kaldırın.",
      "Hareketi savurmadan, omuz kaslarınızı kullanarak tamamlayın.",
    ],
    keyRules: [
      "Dirsek erken bükülmemelidir (Early Elbow Flexion).",
      "Gövde geriye veya yana yatmamalıdır.",
      "Açısal hız kontrollü olmalı, ani sıçramalardan kaçınılmalıdır.",
    ],
  },
];

const STORAGE_KEY_EXERCISE = "rehabpose_selected_exercise";
const STORAGE_KEY_MODE = "rehabpose_evaluation_mode";

export const exerciseService = {
  getExercises(): Exercise[] {
    return SUPPORTED_EXERCISES;
  },

  getExerciseById(id: ExerciseId): Exercise | undefined {
    return SUPPORTED_EXERCISES.find((ex) => ex.id === id);
  },

  saveSelection(exerciseId: ExerciseId, mode: "fixed" | "personalized" = "fixed"): void {
    if (typeof window !== "undefined") {
      localStorage.setItem(STORAGE_KEY_EXERCISE, exerciseId);
      localStorage.setItem(STORAGE_KEY_MODE, mode);
    }
  },

  getSelectedExercise(): ExerciseId | null {
    if (typeof window !== "undefined") {
      return (localStorage.getItem(STORAGE_KEY_EXERCISE) as ExerciseId) || null;
    }
    return null;
  },
};
