import { SessionSummaryData, RepetitionData } from "@/modules/exercise_session";

export type { SessionSummaryData, RepetitionData };

export interface ResultsState {
  summary: SessionSummaryData | null;
  isLoading: boolean;
}
