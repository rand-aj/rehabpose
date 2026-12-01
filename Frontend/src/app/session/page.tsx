import { Suspense } from "react";
import { ExerciseSessionView } from "@/modules/exercise_session";

export default function SessionPage() {
  return (
    <Suspense fallback={<main className="min-h-screen bg-slate-900" />}>
      <ExerciseSessionView />
    </Suspense>
  );
}
