import React from "react";
import { RepetitionData } from "../types/results.types";

interface RepetitionDetailsProps {
  repetitions: RepetitionData[];
}

export function RepetitionDetails({ repetitions }: RepetitionDetailsProps) {
  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 md:p-8 shadow-sm mb-6">
      <h3 className="text-base font-bold text-slate-900 mb-4 flex items-center gap-2">
        <span className="w-2.5 h-2.5 rounded-full bg-blue-600"></span>
        Tekrar Bazlı Biyomekanik Döküm
      </h3>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-slate-200 text-slate-400 font-semibold uppercase tracking-wider">
              <th className="py-3 px-3">Tekrar #</th>
              <th className="py-3 px-3">Değerlendirme</th>
              <th className="py-3 px-3">Erişilen ROM</th>
              <th className="py-3 px-3">Süre</th>
              <th className="py-3 px-3">Geri Bildirim / Not</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {repetitions.map((rep) => (
              <tr key={rep.repNumber} className="hover:bg-slate-50 transition-colors">
                <td className="py-3 px-3 font-bold text-slate-800">
                  Tekrar {rep.repNumber}
                </td>
                <td className="py-3 px-3">
                  <span
                    className={`inline-block px-2.5 py-0.5 rounded-full font-bold text-[11px] ${
                      rep.status === "Correct"
                        ? "bg-emerald-100 text-emerald-800"
                        : rep.status === "Incorrect"
                        ? "bg-red-100 text-red-800"
                        : "bg-amber-100 text-amber-800"
                    }`}
                  >
                    {rep.status === "Correct"
                      ? "Doğru"
                      : rep.status === "Incorrect"
                      ? "Hatalı"
                      : "Eksik"}
                  </span>
                </td>
                <td className="py-3 px-3 font-semibold text-slate-700">
                  {rep.achievedROM}° / {rep.targetROM}°
                </td>
                <td className="py-3 px-3 text-slate-500">
                  {rep.durationSeconds} sn
                </td>
                <td className="py-3 px-3 text-slate-600">
                  {rep.feedbackMessage}
                  {rep.compensatoryMovements?.length > 0 && (
                    <span className="block text-[11px] text-red-500 font-medium mt-0.5">
                      ({rep.compensatoryMovements.join(", ")})
                    </span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
