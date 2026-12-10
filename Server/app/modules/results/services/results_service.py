from app.modules.feature_extraction.models.movement_features import CompletedRepetition
from app.modules.results.models.session_result import SessionResult
from app.modules.sessions.models.session import SessionStatus


class ResultsService:
    """Aggregates post-session repetition summaries from feature tracker data."""

    def aggregate_session(
        self,
        session: SessionStatus,
        completed_repetitions: list[CompletedRepetition] | None = None,
    ) -> SessionResult:
        reps: list[CompletedRepetition] = completed_repetitions or []
        total = len(reps)
        avg_rom = sum(r.rom_deg for r in reps) / total if total > 0 else 0.0
        avg_dur = sum(r.duration_s for r in reps) / total if total > 0 else 0.0
        total_frames = session.total_frames
        rej_rate = (
            round((session.visibility_warnings / total_frames) * 100.0, 2)
            if total_frames > 0
            else 0.0
        )

        return SessionResult(
            session_id=session.session_id,
            exercise_id=session.exercise_id,
            calibration_mode=session.calibration_mode,
            target_rom_deg=session.target_rom_deg,
            physiotherapist_approved=session.physiotherapist_approved,
            total_repetitions=total,
            average_rom_deg=round(avg_rom, 2),
            average_duration_s=round(avg_dur, 2),
            total_frames=total_frames,
            visibility_warnings_count=session.visibility_warnings,
            low_visibility_rejection_rate_pct=rej_rate,
            repetitions=reps,
        )
