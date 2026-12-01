import type { CompensatoryMovementStatus } from "../types/exercise-session.types";

interface Props {
  compensatory: CompensatoryMovementStatus | null;
  exerciseMatch?: boolean;
  feedbackMessage?: string | null;
}

export function MovementFeedback({
  compensatory,
  exerciseMatch = true,
  feedbackMessage,
}: Props) {
  const hasCompensatory = Boolean(compensatory?.detected);
  const hasMismatch = !exerciseMatch && Boolean(feedbackMessage);

  if (!hasCompensatory && !hasMismatch) return null;

  return (
    <div className="alert-card alert-card--posture" role="alert">
      <div className="alert-card-header">
        <span>⚠</span>
        <span>{hasMismatch ? "Egzersiz Formu Uyarısı" : "Duruş Uyarısı"}</span>
      </div>
      <ul className="alert-card-list">
        {hasMismatch && <li>{feedbackMessage}</li>}
        {hasCompensatory &&
          compensatory?.messages.map((msg, i) => <li key={i}>{msg}</li>)}
      </ul>
    </div>
  );
}
