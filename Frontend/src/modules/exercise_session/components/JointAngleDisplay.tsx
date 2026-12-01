import type { FeatureExtractionResult } from "../types/exercise-session.types";

interface Props {
  features: FeatureExtractionResult | null;
}

export function JointAngleDisplay({ features }: Props) {
  const angle = Math.round(features?.joint_angle_deg ?? 0);
  const rawAngle = Math.round(features?.raw_joint_angle_deg ?? 0);
  const isSmoothed = features && Math.abs(features.joint_angle_deg - features.raw_joint_angle_deg) > 1;

  return (
    <div className="feature-card">
      <div className="feature-label">Eklem Açısı</div>
      <div className="feature-value large">
        {angle}
        <span className="feature-unit">°</span>
      </div>
      {isSmoothed && (
        <div className="feature-sub">Ham: {rawAngle}°</div>
      )}
      {!features && (
        <div className="feature-sub">Kalibrasyon bekleniyor…</div>
      )}
    </div>
  );
}
