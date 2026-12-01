import React from "react";
import { SessionSummaryData } from "../types/results.types";

interface SessionSummaryProps {
  summary: SessionSummaryData;
}

export function SessionSummary({ summary }: SessionSummaryProps) {
  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 md:p-8 shadow-sm mb-6">
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 mb-6 pb-6 border-b border-slate-100">
        <div>
          <span className="inline-block px-3 py-1 bg-blue-50 text-blue-700 text-xs font-bold rounded-full mb-2">
            Tamamlandı • {summary.date}
          </span>
          <h2 className="text-2xl font-black text-slate-900">
            {summary.exerciseName}
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Değerlendirme Modu:{" "}
            <span className="font-semibold text-slate-700">
              {summary.evaluationMode === "personalized"
                ? "Kişiselleştirilmiş ROM"
                : "Standart Sabit Eşik"}
            </span>{" "}
            • Hedef Eşik: <span className="font-semibold">{summary.targetROM}°</span>
          </p>
        </div>

        <div className="text-left md:text-right">
          <span className="text-xs text-slate-400 block">Başarı Skoru</span>
          <span className="text-4xl font-black text-blue-600">
            %{summary.accuracyRate}
          </span>
        </div>
      </div>

      {/* Metric Cards Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        {/* Total Reps */}
        <div className="p-4 bg-slate-50 rounded-xl border border-slate-100">
          <span className="text-xs text-slate-500 block mb-1">Toplam Tekrar</span>
          <span className="text-2xl font-black text-slate-900">
            {summary.totalRepetitions}
          </span>
        </div>

        {/* Correct Reps */}
        <div className="p-4 bg-emerald-50/70 border border-emerald-100 rounded-xl">
          <span className="text-xs text-emerald-700 font-bold block mb-1">
            Doğru Tekrar
          </span>
          <span className="text-2xl font-black text-emerald-800">
            {summary.correctRepetitions}
          </span>
        </div>

        {/* Incorrect Reps */}
        <div className="p-4 bg-red-50/70 border border-red-100 rounded-xl">
          <span className="text-xs text-red-700 font-bold block mb-1">
            Hatalı Form
          </span>
          <span className="text-2xl font-black text-red-800">
            {summary.incorrectRepetitions}
          </span>
        </div>

        {/* Average ROM */}
        <div className="p-4 bg-blue-50/70 border border-blue-100 rounded-xl">
          <span className="text-xs text-blue-700 font-bold block mb-1">
            Ortalama ROM
          </span>
          <span className="text-2xl font-black text-blue-800">
            {summary.averageROM}°
          </span>
        </div>
      </div>
    </div>
  );
}
