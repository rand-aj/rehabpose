import type { ExerciseId } from "../types/exercise-session.types";

interface Props {
  exerciseId: ExerciseId;
  isStreaming: boolean;
  onExerciseChange: (id: ExerciseId) => void;
  onStart: () => void;
  onEnd: () => void;
}

export function SessionControls({
  exerciseId,
  isStreaming,
  onExerciseChange,
  onStart,
  onEnd,
}: Props) {
  return (
    <div className="controls-row">
      {/* Exercise selector */}
      <div className="select-row">
        <span className="select-label">Egzersiz</span>
        <select
          className="exercise-select"
          value={exerciseId}
          disabled={isStreaming}
          onChange={(e) => onExerciseChange(e.target.value as ExerciseId)}
        >
          <option value="elbow_flexion">Dirsek Fleksiyonu</option>
          <option value="shoulder_flexion">Omuz Fleksiyonu</option>
        </select>
      </div>

      {/* Action buttons */}
      {!isStreaming ? (
        <button type="button" className="btn btn-primary" onClick={onStart}>
          ▶ Kamerayı Başlat
        </button>
      ) : (
        <button type="button" className="btn btn-danger" onClick={onEnd}>
          ■ Seansı Bitir
        </button>
      )}
    </div>
  );
}
