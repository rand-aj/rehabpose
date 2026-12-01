"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ROUTES } from "@/core/routes";
import { SessionSummaryData } from "../types/results.types";
import { resultsService } from "../services/resultsService";
import { SessionSummary } from "./SessionSummary";
import { RepetitionDetails } from "./RepetitionDetails";
import { FinalFeedback } from "./FinalFeedback";

export function ResultsView() {
  const router = useRouter();
  const [summary, setSummary] = useState<SessionSummaryData | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    const data = resultsService.getLatestResult();
    if (data) {
      setSummary(data);
    } else {
      // Fallback demo summary if accessed directly without running a session
      setSummary({
        sessionId: "session_demo",
        exerciseId: "elbow_flexion",
        exerciseName: "Dirsek Fleksiyonu ve Ekstansiyonu",
        evaluationMode: "fixed",
        targetROM: 135,
        totalRepetitions: 5,
        correctRepetitions: 4,
        incorrectRepetitions: 1,
        incompleteRepetitions: 0,
        averageROM: 132,
        durationSeconds: 28,
        accuracyRate: 80,
        repetitions: [
          {
            repNumber: 1,
            status: "Correct",
            achievedROM: 134,
            targetROM: 135,
            durationSeconds: 3.2,
            compensatoryMovements: [],
            feedbackMessage: "Kusursuz form ve açı.",
            timestamp: "14:20:10",
          },
          {
            repNumber: 2,
            status: "Correct",
            achievedROM: 136,
            targetROM: 135,
            durationSeconds: 3.1,
            compensatoryMovements: [],
            feedbackMessage: "Başarılı ve dengeli hareket.",
            timestamp: "14:20:15",
          },
          {
            repNumber: 3,
            status: "Incorrect",
            achievedROM: 118,
            targetROM: 135,
            durationSeconds: 2.8,
            compensatoryMovements: ["Hafif omuz kompanzasyonu"],
            feedbackMessage: "Hedef açıya ulaşılamadan indirildi.",
            timestamp: "14:20:20",
          },
          {
            repNumber: 4,
            status: "Correct",
            achievedROM: 135,
            targetROM: 135,
            durationSeconds: 3.4,
            compensatoryMovements: [],
            feedbackMessage: "Çok iyi stabilizasyon.",
            timestamp: "14:20:26",
          },
          {
            repNumber: 5,
            status: "Correct",
            achievedROM: 137,
            targetROM: 135,
            durationSeconds: 3.3,
            compensatoryMovements: [],
            feedbackMessage: "Harika bitiriş!",
            timestamp: "14:20:32",
          },
        ],
        date: new Date().toLocaleDateString("tr-TR"),
      });
    }
    setIsLoading(false);
  }, []);

  if (isLoading) {
    return (
      <main className="min-h-screen bg-slate-50 flex items-center justify-center">
        <p className="text-sm font-semibold text-slate-500">
          Sonuçlar yükleniyor...
        </p>
      </main>
    );
  }

  if (!summary) return null;

  return (
    <main className="min-h-screen bg-slate-50 py-10 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        {/* Top Header */}
        <div className="flex items-center justify-between mb-8">
          <Link
            href={ROUTES.HOME}
            className="inline-flex items-center text-sm font-semibold text-slate-500 hover:text-slate-800 transition-colors gap-2"
          >
            <svg
              className="w-4 h-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M10 19l-7-7m0 0l7-7m-7 7h18"
              />
            </svg>
            Ana Sayfaya Dön
          </Link>
          <span className="text-xs font-semibold tracking-wider text-slate-400 uppercase">
            Oturum Raporu
          </span>
        </div>

        {/* Summary Card */}
        <SessionSummary summary={summary} />

        {/* Final Feedback */}
        <FinalFeedback summary={summary} />

        {/* Repetition Breakdown Table */}
        <RepetitionDetails repetitions={summary.repetitions} />

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4 bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
          <button
            onClick={() => router.push(ROUTES.EXERCISES)}
            className="w-full sm:w-auto px-6 py-3 border border-slate-300 text-slate-700 hover:bg-slate-50 rounded-xl text-xs font-semibold transition-colors cursor-pointer"
          >
            Farklı Egzersiz Seç
          </button>

          <button
            onClick={() => router.push(ROUTES.SESSION)}
            className="w-full sm:w-auto px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold shadow-md shadow-blue-200 transition-colors cursor-pointer"
          >
            Aynı Egzersizi Tekrar Yap →
          </button>
        </div>
      </div>
    </main>
  );
}
