"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ROUTES } from "@/core/routes";
import { Exercise, EvaluationMode } from "../types/exercise.types";
import { exerciseService } from "../services/exerciseSelectionService";
import { ExerciseList } from "./ExerciseList";

export function ExerciseSelection() {
  const router = useRouter();
  const exercises = exerciseService.getExercises();

  const [selectedExercise, setSelectedExercise] = useState<Exercise>(exercises[0]);
  const [evaluationMode, setEvaluationMode] = useState<EvaluationMode>("fixed");

  const handleStart = () => {
    if (!selectedExercise) return;
    exerciseService.saveSelection(selectedExercise.id, evaluationMode);

    if (evaluationMode === "personalized") {
      router.push(ROUTES.CALIBRATION);
    } else {
      router.push(ROUTES.SESSION);
    }
  };

  return (
    <main className="min-h-screen bg-slate-50 py-10 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        {/* Navigation Bar */}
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
            Adım 1 / 3: Egzersiz Seçimi
          </span>
        </div>

        {/* Header */}
        <div className="text-center mb-10">
          <h1 className="text-3xl md:text-4xl font-extrabold text-slate-900 tracking-tight mb-3">
            Rehabilitasyon Egzersizini Seçin
          </h1>
          <p className="text-slate-600 text-sm md:text-base max-w-xl mx-auto">
            Değerlendirmek istediğiniz hareketi seçin ve fiziksel hareket
            kapasitenize uygun değerlendirme modunu belirleyin.
          </p>
        </div>

        {/* Exercise List */}
        <div className="mb-10">
          <h2 className="text-base font-bold text-slate-900 mb-4 flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-blue-600"></span>
            1. Desteklenen Egzersizler
          </h2>
          <ExerciseList
            exercises={exercises}
            selectedExercise={selectedExercise}
            onSelectExercise={(ex) => setSelectedExercise(ex)}
          />
        </div>

        {/* Evaluation Track Selection (Conditional Reference) */}
        <div className="bg-white rounded-2xl border border-slate-200/80 p-6 md:p-8 shadow-sm mb-10">
          <h2 className="text-base font-bold text-slate-900 mb-2 flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-blue-600"></span>
            2. Değerlendirme Modu (Koşullu Referans)
          </h2>
          <p className="text-xs text-slate-500 mb-6">
            Standart hedef açıya ulaşabiliyorsanız sabit eşikleri, hareket kısıtlılığınız varsa fizyoterapist onaylı kişiselleştirilmiş kalibrasyonu tercih edin.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <label
              className={`cursor-pointer rounded-xl p-4 border-2 transition-all flex items-start gap-3.5 ${
                evaluationMode === "fixed"
                  ? "border-blue-600 bg-blue-50/50"
                  : "border-slate-200 hover:border-slate-300"
              }`}
            >
              <input
                type="radio"
                name="eval_mode"
                value="fixed"
                checked={evaluationMode === "fixed"}
                onChange={() => setEvaluationMode("fixed")}
                className="mt-1 text-blue-600 focus:ring-blue-500"
              />
              <div>
                <span className="block font-bold text-sm text-slate-900">
                  Sabit Biyomekanik Eşikler
                </span>
                <span className="block text-xs text-slate-600 mt-1 leading-relaxed">
                  Standart sağlıklı eklem hareket açıklığına göre değerlendirilir. Hedef açıya erişebilen bireyler için uygundur.
                </span>
              </div>
            </label>

            <label
              className={`cursor-pointer rounded-xl p-4 border-2 transition-all flex items-start gap-3.5 ${
                evaluationMode === "personalized"
                  ? "border-blue-600 bg-blue-50/50"
                  : "border-slate-200 hover:border-slate-300"
              }`}
            >
              <input
                type="radio"
                name="eval_mode"
                value="personalized"
                checked={evaluationMode === "personalized"}
                onChange={() => setEvaluationMode("personalized")}
                className="mt-1 text-blue-600 focus:ring-blue-500"
              />
              <div>
                <span className="block font-bold text-sm text-slate-900">
                  Kişiselleştirilmiş ROM Kalibrasyonu
                </span>
                <span className="block text-xs text-slate-600 mt-1 leading-relaxed">
                  Ağrısız maksimum hareket açıklığınız ölçülür ve fizyoterapist onaylı kişisel profilinize göre değerlendirme yapılır.
                </span>
              </div>
            </label>
          </div>
        </div>

        {/* Action Button */}
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4 bg-slate-100 p-5 rounded-2xl">
          <div className="text-center sm:text-left">
            <p className="text-xs text-slate-500">Seçili Egzersiz:</p>
            <p className="text-sm font-bold text-slate-900">
              {selectedExercise.turkishName} —{" "}
              {evaluationMode === "fixed" ? "Sabit Eşik" : "Kişisel Kalibrasyon"}
            </p>
          </div>

          <button
            onClick={handleStart}
            className="w-full sm:w-auto inline-flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 text-white font-semibold px-8 py-3.5 rounded-xl shadow-md shadow-blue-200 transition-all cursor-pointer"
          >
            {evaluationMode === "personalized"
              ? "Kalibrasyona Başla"
              : "Canlı Seansa Başla"}
            <span aria-hidden="true">→</span>
          </button>
        </div>
      </div>
    </main>
  );
}
