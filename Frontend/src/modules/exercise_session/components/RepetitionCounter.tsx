import type { FeatureExtractionResult } from "../types/exercise-session.types";

interface Props {
  features: FeatureExtractionResult | null;
}

export function RepetitionCounter({ features }: Props) {
  const count = features?.repetition_count ?? 0;
  const phase = features?.repetition_phase ?? "START_POSITION";

  const phaseLabels: Record<string, string> = {
    START_POSITION: "Başlangıçta",
    MOVING: "Hareket Ediyor",
    TARGET_POSITION: "Hedefte",
    RETURNING: "Dönüyor",
    COMPLETED: "Tamamlandı",
  };

  return (
    <div className="feature-card" style={{ textAlign: "center" }}>
      <div className="feature-label">Tekrar Sayısı</div>
      <div className="rep-count">{count}</div>
      <span className={`phase-badge phase-${phase}`}>
        {phaseLabels[phase] ?? phase}
      </span>
    </div>
  );
}
