import React from "react";

interface RepetitionCounterProps {
  currentRep: number;
  targetReps: number;
  correctCount: number;
  incorrectCount: number;
  incompleteCount: number;
}

export function RepetitionCounter({
  currentRep,
  targetReps,
  correctCount,
  incorrectCount,
  incompleteCount,
}: RepetitionCounterProps) {
  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
      {/* Top Rep Indicator */}
      <div className="flex items-center justify-between mb-4 pb-3 border-b border-slate-100">
        <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
          Tekrar İlerlemesi
        </span>
        <span className="text-sm font-black text-blue-600">
          {currentRep} / {targetReps} Tekrar
        </span>
      </div>

      {/* 3 Categories Breakdown (Per 2209-A: Correct, Incorrect, Incomplete) */}
      <div className="grid grid-cols-3 gap-2 text-center">
        {/* Correct */}
        <div className="bg-emerald-50 border border-emerald-100 p-2.5 rounded-xl">
          <span className="text-xs font-bold text-emerald-700 block">Doğru</span>
          <span className="text-2xl font-black text-emerald-800">
            {correctCount}
          </span>
        </div>

        {/* Incorrect */}
        <div className="bg-red-50 border border-red-100 p-2.5 rounded-xl">
          <span className="text-xs font-bold text-red-700 block">Hatalı</span>
          <span className="text-2xl font-black text-red-800">
            {incorrectCount}
          </span>
        </div>

        {/* Incomplete (State Machine Detected) */}
        <div className="bg-amber-50 border border-amber-100 p-2.5 rounded-xl">
          <span className="text-xs font-bold text-amber-700 block">Eksik</span>
          <span className="text-2xl font-black text-amber-800">
            {incompleteCount}
          </span>
        </div>
      </div>
    </div>
  );
}
