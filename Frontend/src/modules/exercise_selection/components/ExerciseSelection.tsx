"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useState } from "react";
import { ROUTES } from "@/core/routes";

interface Exercise {
  id: string;
  name: string;
  description: string;
  illustration_url?: string;
}

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000/api";

export function ExerciseSelection() {
  const [exercises, setExercises] = useState<Exercise[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch(`${API_URL}/exercises`)
      .then((r) => r.json())
      .then((data: Exercise[]) => {
        setExercises(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(String(err));
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <main className="rehab-grid-bg min-h-screen flex items-center justify-center">
        <div className="bg-white/90 border border-slate-200 rounded-2xl px-6 py-4 shadow-sm text-sm font-medium text-slate-600">
          Egzersizler yükleniyor…
        </div>
      </main>
    );
  }

  return (
    <main className="rehab-grid-bg min-h-screen px-6 py-12">
      <div className="max-w-4xl mx-auto">
        {/* Stepper */}
        <div className="flex items-center justify-center gap-2 text-xs font-semibold mb-8">
          <span className="px-3 py-1 rounded-full bg-blue-600 text-white shadow-xs">
            1. Egzersiz Seçimi
          </span>
          <span className="text-slate-300">—</span>
          <span className="px-3 py-1 rounded-full bg-white/80 text-slate-400 border border-slate-200">
            2. Hazırlık
          </span>
          <span className="text-slate-300">—</span>
          <span className="px-3 py-1 rounded-full bg-white/80 text-slate-400 border border-slate-200">
            3. Canlı Seans
          </span>
        </div>

        <div className="text-center mb-8">
          <h1 className="text-3xl font-extrabold text-slate-900 mb-2">
            Egzersiz Seçin
          </h1>
          <p className="text-slate-600 text-sm">
            Bugün değerlendirmek istediğiniz üst ekstremite egzersizini seçin.
          </p>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-2xl p-4 mb-6 text-red-700 text-sm font-medium">
            Sunucuya bağlanılamadı: {error}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {exercises.map((ex) => {
            const imgSrc =
              ex.illustration_url ?? `/images/exercises/${ex.id}.svg`;
            const jointBadge =
              ex.id === "elbow_flexion"
                ? "Omuz · Dirsek · Bilek"
                : "Kalça · Omuz · Dirsek";

            return (
              <Link
                key={ex.id}
                href={`${ROUTES.INSTRUCTIONS}?exercise=${ex.id}`}
                className="group flex flex-col bg-white/95 backdrop-blur-xs border border-slate-200/90 rounded-3xl p-6 shadow-md shadow-slate-200/60 hover:shadow-xl hover:border-blue-400 hover:-translate-y-0.5 transition-all"
              >
                <div className="w-full h-48 bg-slate-50 rounded-2xl overflow-hidden flex items-center justify-center mb-5 border border-slate-200/70">
                  <Image
                    src={imgSrc}
                    alt={ex.name}
                    width={280}
                    height={200}
                    className="w-full h-full object-contain p-2 group-hover:scale-[1.03] transition-transform"
                  />
                </div>

                <div className="flex items-center justify-between gap-2 mb-2">
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-100 text-[11px] font-semibold">
                    {jointBadge}
                  </span>
                  <span className="text-[11px] font-medium text-slate-400">
                    2D Poz Takibi
                  </span>
                </div>

                <h2 className="text-xl font-bold text-slate-900 mb-1.5">
                  {ex.name}
                </h2>
                <p className="text-slate-600 text-sm leading-relaxed flex-1">
                  {ex.description}
                </p>

                <div className="mt-5 pt-4 border-t border-slate-100 flex items-center justify-between text-blue-600 text-sm font-semibold">
                  <span>Egzersizi Seç</span>
                  <span className="group-hover:translate-x-1 transition-transform" aria-hidden="true">
                    →
                  </span>
                </div>
              </Link>
            );
          })}
        </div>

        <div className="text-center mt-10">
          <Link
            href={ROUTES.HOME}
            className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-500 hover:text-slate-800 transition-colors"
          >
            ← Ana Sayfaya Dön
          </Link>
        </div>
      </div>
    </main>
  );
}
