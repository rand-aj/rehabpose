import React from "react";
import { Exercise } from "../types/exercise.types";
import { ExerciseCard } from "./ExerciseCard";

interface ExerciseListProps {
  exercises: Exercise[];
  selectedExercise: Exercise | null;
  onSelectExercise: (exercise: Exercise) => void;
}

export function ExerciseList({
  exercises,
  selectedExercise,
  onSelectExercise,
}: ExerciseListProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6 w-full">
      {exercises.map((exercise) => (
        <ExerciseCard
          key={exercise.id}
          exercise={exercise}
          isSelected={selectedExercise?.id === exercise.id}
          onSelect={onSelectExercise}
        />
      ))}
    </div>
  );
}
