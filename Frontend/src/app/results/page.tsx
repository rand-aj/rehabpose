import { Suspense } from "react";
import { ResultsView } from "@/modules/results";

export default function ResultsPage() {
  return (
    <Suspense fallback={<main className="min-h-screen bg-slate-950" />}>
      <ResultsView />
    </Suspense>
  );
}
