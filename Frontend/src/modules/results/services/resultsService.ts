import { exerciseSessionService } from "@/modules/exercise_session";
import { SessionSummaryData } from "../types/results.types";

export const resultsService = {
  getLatestResult(): SessionSummaryData | null {
    return exerciseSessionService.getLastSessionResult();
  },
};
