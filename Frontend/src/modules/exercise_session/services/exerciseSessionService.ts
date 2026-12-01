import { SessionSummaryData, RepetitionData } from "../types/exercise-session.types";

const SESSION_STORAGE_KEY = "rehabpose_last_session_result";

export const exerciseSessionService = {
  saveSessionResult(summary: SessionSummaryData): void {
    if (typeof window !== "undefined") {
      localStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify(summary));
    }
  },

  getLastSessionResult(): SessionSummaryData | null {
    if (typeof window !== "undefined") {
      const data = localStorage.getItem(SESSION_STORAGE_KEY);
      if (data) {
        try {
          return JSON.parse(data);
        } catch {
          return null;
        }
      }
    }
    return null;
  },

  calculateSummary(
    sessionId: string,
    exerciseId: any,
    exerciseName: string,
    evaluationMode: any,
    targetROM: number,
    repetitions: RepetitionData[],
    durationSeconds: number
  ): SessionSummaryData {
    const total = repetitions.length;
    const correct = repetitions.filter((r) => r.status === "Correct").length;
    const incorrect = repetitions.filter((r) => r.status === "Incorrect").length;
    const incomplete = repetitions.filter((r) => r.status === "Incomplete").length;

    const avgROM =
      total > 0
        ? Math.round(
            repetitions.reduce((acc, curr) => acc + curr.achievedROM, 0) / total
          )
        : 0;

    const accuracyRate = total > 0 ? Math.round((correct / total) * 100) : 0;

    return {
      sessionId,
      exerciseId,
      exerciseName,
      evaluationMode,
      targetROM,
      totalRepetitions: total,
      correctRepetitions: correct,
      incorrectRepetitions: incorrect,
      incompleteRepetitions: incomplete,
      averageROM: avgROM,
      durationSeconds,
      accuracyRate,
      repetitions,
      date: new Date().toLocaleDateString("tr-TR"),
    };
  },
};
