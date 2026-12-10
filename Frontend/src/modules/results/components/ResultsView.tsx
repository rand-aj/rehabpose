"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { ROUTES } from "@/core/routes";
import { fetchSessionResults } from "../services/resultsService";
import type { SessionResultData } from "../types/results.types";

const EXERCISE_LABELS: Record<string, string> = {
  elbow_flexion: "Dirsek Fleksiyonu",
  shoulder_flexion: "Omuz Fleksiyonu",
};

export function ResultsView() {
  const params = useSearchParams();
  const sessionId = params.get("sessionId");

  const [data, setData] = useState<SessionResultData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(Boolean(sessionId));

  useEffect(() => {
    if (!sessionId) {
      setLoading(false);
      return;
    }
    let active = true;
    fetchSessionResults(sessionId)
      .then((res) => {
        if (active) {
          setData(res);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (active) {
          setError(err instanceof Error ? err.message : String(err));
          setLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, [sessionId]);

  if (loading) {
    return (
      <main className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-6">
        <p className="text-sm text-slate-400">Seans sonuçları yükleniyor...</p>
      </main>
    );
  }

  if (!sessionId || error || !data) {
    return (
      <main className="min-h-screen bg-slate-950 text-slate-100 flex flex-col items-center justify-center p-6 gap-4">
        <h1 className="text-xl font-bold">Seans Sonucu Bulunamadı</h1>
        <p className="text-sm text-slate-400">
          {error ?? "Geçerli bir seans kimliği belirtilmedi."}
        </p>
        <Link
          href={ROUTES.EXERCISES}
          className="px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-sm font-semibold text-white"
        >
          Egzersizlere Dön
        </Link>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 px-6 py-10">
      <div className="max-w-4xl mx-auto space-y-6">
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
          <div>
            <p className="text-xs uppercase tracking-wider text-blue-400 font-semibold">
              REHABPOSE — Seans Özeti
            </p>
            <h1 className="text-2xl font-bold mt-1 text-white">
              {EXERCISE_LABELS[data.exercise_id] ?? data.exercise_id}
            </h1>
          </div>
          <div className="flex gap-3">
            <Link
              href={`${ROUTES.SESSION}?exercise=${data.exercise_id}`}
              className="px-4 py-2 rounded-xl border border-slate-700 hover:bg-slate-800 text-sm font-medium"
            >
              Tekrar Dene
            </Link>
            <Link
              href={ROUTES.EXERCISES}
              className="px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-sm font-semibold text-white"
            >
              Egzersizlere Dön
            </Link>
          </div>
        </header>

        {/* Calibration & Summary Cards */}
        <section className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4">
            <div className="text-xs text-slate-400">Toplam Tekrar</div>
            <div className="text-2xl font-bold mt-1">{data.total_repetitions}</div>
          </div>
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4">
            <div className="text-xs text-slate-400">Ortalama ROM</div>
            <div className="text-2xl font-bold mt-1">{data.average_rom_deg}°</div>
            <div className="text-xs text-slate-500 mt-1">
              Hedef: {data.target_rom_deg}° (
              {data.calibration_mode === "personalized" ? "Kişiye Özel" : "Sabit Eşik"})
            </div>
          </div>
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4">
            <div className="text-xs text-slate-400">Ortalama Süre</div>
            <div className="text-2xl font-bold mt-1">{data.average_duration_s} sn</div>
          </div>
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4">
            <div className="text-xs text-slate-400">Düşük Görünürlük Oranı</div>
            <div className="text-2xl font-bold mt-1">
              %{data.low_visibility_rejection_rate_pct}
            </div>
            <div className="text-xs text-slate-500 mt-1">
              {data.visibility_warnings_count} / {data.total_frames} kare
            </div>
          </div>
        </section>

        {data.calibration_mode === "personalized" && (
          <div className="bg-blue-950/40 border border-blue-800/60 rounded-xl px-4 py-3 text-xs text-blue-200">
            Kişiselleştirilmiş ROM hedefi ({data.target_rom_deg}°){" "}
            {data.physiotherapist_approved
              ? "fizyoterapist onayı ile uygulanmıştır."
              : "fizyoterapist onayı beklemektedir."}
          </div>
        )}

        {/* Repetitions Table */}
        <section className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden">
          <div className="px-5 py-3.5 border-b border-slate-800 font-semibold text-sm">
            Tekrar Detayları
          </div>
          {data.repetitions.length === 0 ? (
            <div className="p-6 text-sm text-slate-400 text-center">
              Bu seansta tamamlanmış tekrar kaydedilmedi.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="bg-slate-950/60 text-xs uppercase text-slate-400">
                  <tr>
                    <th className="px-4 py-3">#</th>
                    <th className="px-4 py-3">Süre</th>
                    <th className="px-4 py-3">Min / Maks</th>
                    <th className="px-4 py-3">ROM</th>
                    <th className="px-4 py-3">Durum</th>
                    <th className="px-4 py-3">Telafi Hareketleri</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800">
                  {data.repetitions.map((rep) => (
                    <tr key={rep.rep_number}>
                      <td className="px-4 py-3 font-medium">{rep.rep_number}</td>
                      <td className="px-4 py-3">{rep.duration_s} sn</td>
                      <td className="px-4 py-3">
                        {rep.min_angle_deg}° / {rep.max_angle_deg}°
                      </td>
                      <td className="px-4 py-3 font-semibold">{rep.rom_deg}°</td>
                      <td className="px-4 py-3">
                        <span
                          className={`px-2 py-0.5 rounded-full text-xs font-semibold ${
                            rep.classification === "Correct"
                              ? "bg-emerald-950 text-emerald-300 border border-emerald-800"
                              : "bg-amber-950 text-amber-300 border border-amber-800"
                          }`}
                        >
                          {rep.classification}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-xs text-slate-400">
                        {rep.compensatory_types.length > 0
                          ? rep.compensatory_types.join(", ")
                          : "Yok"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
