import { Suspense } from "react";
import { ExerciseInstructionsView } from "@/modules/exercise_instructions";

export default function InstructionsPage() {
  return (
    <Suspense fallback={<main className="min-h-screen bg-slate-50" />}>
      <ExerciseInstructionsView />
    </Suspense>
  );
}
