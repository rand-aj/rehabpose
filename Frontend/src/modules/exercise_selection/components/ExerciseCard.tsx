import React from "react";
import { Exercise } from "../types/exercise.types";

interface ExerciseCardProps {
  exercise: Exercise;
  isSelected: boolean;
  onSelect: (exercise: Exercise) => void;
}

export function ExerciseCard({
  exercise,
  isSelected,
  onSelect,
}: ExerciseCardProps) {
  return (
    <div
      onClick={() => onSelect(exercise)}
      className={`cursor-pointer rounded-2xl p-6 transition-all border-2 text-left bg-white shadow-sm hover:shadow-md ${
        isSelected
          ? "border-blue-600 ring-4 ring-blue-50 shadow-blue-100"
          : "border-slate-200 hover:border-slate-300"
      }`}
    >
      <div className="flex items-start justify-between gap-4 mb-4">
        <div>
          <span className="inline-block px-3 py-1 rounded-full text-xs font-semibold bg-blue-50 text-blue-700 mb-2">
            {exercise.targetJoint}
          </span>
          <h3 className="text-xl font-bold text-slate-900 leading-snug">
            {exercise.turkishName}
          </h3>
          <p className="text-xs font-medium text-slate-400">
            {exercise.name}
          </p>
        </div>

        <div
          className={`w-6 h-6 rounded-full border-2 flex items-center justify-center shrink-0 mt-1 transition-colors ${
            isSelected
              ? "border-blue-600 bg-blue-600 text-white"
              : "border-slate-300 bg-white"
          }`}
        >
          {isSelected && (
            <svg
              className="w-3.5 h-3.5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={3}
                d="M5 13l4 4L19 7"
              />
            </svg>
          )}
        </div>
      </div>

      <p className="text-slate-600 text-sm mb-5 leading-relaxed">
        {exercise.description}
      </p>

      {/* Target Metrics */}
      <div className="grid grid-cols-2 gap-3 p-3.5 bg-slate-50 rounded-xl mb-4 text-xs">
        <div>
          <span className="text-slate-500 block">Hedef ROM:</span>
          <span className="font-bold text-slate-800 text-sm">
            ≥ {exercise.standardTargetROM}°
          </span>
        </div>
        <div>
          <span className="text-slate-500 block">Önerilen Tekrar:</span>
          <span className="font-bold text-slate-800 text-sm">
            {exercise.recommendedReps} Tekrar
          </span>
        </div>
      </div>

      {/* Key Landmarks */}
      <div>
        <span className="text-xs font-semibold text-slate-500 block mb-1.5">
          İzlenen Eklemler:
        </span>
        <div className="flex flex-wrap gap-1.5">
          {exercise.targetLandmarks.map((landmark, idx) => (
            <span
              key={idx}
              className="px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 text-xs font-medium"
            >
              {landmark}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
