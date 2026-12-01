import React from "react";
import { CalibrationPhase } from "../types/calibration.types";

interface CalibrationStatusStepperProps {
  currentPhase: CalibrationPhase;
}

export function CalibrationStatusStepper({
  currentPhase,
}: CalibrationStatusStepperProps) {
  const steps = [
    { id: 1, title: "1. Hazırlık", phase: "ready" },
    { id: 2, title: "2. Ölçüm", phase: "measuring" },
    { id: 3, title: "3. Terapist Onayı", phase: "review" },
  ];

  const getStepStatus = (stepPhase: string) => {
    if (currentPhase === "approved") return "completed";
    if (currentPhase === "review") {
      return stepPhase === "review"
        ? "active"
        : "completed";
    }
    if (currentPhase === "measuring" || currentPhase === "countdown") {
      return stepPhase === "measuring"
        ? "active"
        : stepPhase === "ready"
        ? "completed"
        : "pending";
    }
    return stepPhase === "ready" ? "active" : "pending";
  };

  return (
    <div className="flex items-center justify-between max-w-lg mx-auto mb-6">
      {steps.map((step, idx) => {
        const status = getStepStatus(step.phase);
        return (
          <React.Fragment key={step.id}>
            <div className="flex items-center gap-2">
              <div
                className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold transition-all ${
                  status === "completed"
                    ? "bg-emerald-600 text-white"
                    : status === "active"
                    ? "bg-blue-600 text-white ring-4 ring-blue-100"
                    : "bg-slate-200 text-slate-500"
                }`}
              >
                {status === "completed" ? "✓" : step.id}
              </div>
              <span
                className={`text-xs font-semibold ${
                  status === "active"
                    ? "text-blue-700"
                    : status === "completed"
                    ? "text-emerald-700"
                    : "text-slate-400"
                }`}
              >
                {step.title}
              </span>
            </div>
            {idx < steps.length - 1 && (
              <div className="flex-1 h-0.5 bg-slate-200 mx-3"></div>
            )}
          </React.Fragment>
        );
      })}
    </div>
  );
}
