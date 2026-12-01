from app.modules.feature_extraction.models.movement_features import CompletedRepetition
from app.modules.fixed_thresholds.services.threshold_service import ThresholdService
from app.modules.rule_based_evaluation.models.evaluation_result import RuleEvaluationResult


class RuleEngine:
    """Evaluates completed or aborted repetitions against Fixed or Personalized ROM references."""

    def __init__(self, threshold_service: ThresholdService | None = None) -> None:
        self._thresholds = threshold_service or ThresholdService()

    def evaluate_repetition(
        self,
        exercise_id: str,
        rep: CompletedRepetition | None,
        personalized_target_rom_deg: float | None = None,
        aborted_incomplete: bool = False,
        incomplete_reason: str | None = None,
    ) -> RuleEvaluationResult:
        cfg = self._thresholds.get_thresholds(exercise_id)
        if cfg is None:
            raise ValueError(f"Unsupported exercise: {exercise_id}")

        reference_mode = (
            "personalized" if personalized_target_rom_deg is not None else "fixed"
        )
        target_rom = (
            personalized_target_rom_deg
            if personalized_target_rom_deg is not None
            else cfg.min_rom
        )

        if aborted_incomplete or rep is None:
            return RuleEvaluationResult(
                classification="Incomplete",
                reference_mode=reference_mode,
                rom_deg=rep.rom_deg if rep else 0.0,
                target_rom_deg=target_rom,
                reasons=[incomplete_reason or "Hareket tamamlanmadı."],
            )

        reasons: list[str] = []
        if rep.rom_deg < target_rom:
            reasons.append(
                f"Yetersiz hareket açıklığı ({rep.rom_deg:.1f}° < {target_rom:.1f}°)."
            )
        if rep.compensatory_types:
            reasons.extend(rep.compensatory_types)
        if not (cfg.min_duration_s <= rep.duration_s <= cfg.max_duration_s):
            reasons.append("Hareket süresi önerilen aralığın dışında.")

        classification = "Incorrect" if reasons else "Correct"
        return RuleEvaluationResult(
            classification=classification,
            reference_mode=reference_mode,
            rom_deg=rep.rom_deg,
            target_rom_deg=target_rom,
            reasons=reasons,
        )
