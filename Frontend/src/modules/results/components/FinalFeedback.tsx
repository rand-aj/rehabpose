import React from "react";
import { SessionSummaryData } from "../types/results.types";

interface FinalFeedbackProps {
  summary: SessionSummaryData;
}

export function FinalFeedback({ summary }: FinalFeedbackProps) {
  const isHighPerformance = summary.accuracyRate >= 80;

  return (
    <div
      className={`p-6 rounded-2xl border mb-6 shadow-sm ${
        isHighPerformance
          ? "bg-emerald-50/60 border-emerald-200 text-emerald-900"
          : "bg-blue-50/60 border-blue-200 text-blue-900"
      }`}
    >
      <h3 className="text-sm font-bold uppercase tracking-wider mb-2 flex items-center gap-2">
        <span
          className={`w-2.5 h-2.5 rounded-full ${
            isHighPerformance ? "bg-emerald-600" : "bg-blue-600"
          }`}
        />
        Genel Rehabilitasyon Değerlendirmesi
      </h3>

      <p className="text-xs md:text-sm leading-relaxed mb-4">
        {isHighPerformance
          ? `Tebrikler! ${summary.exerciseName} seansını %${summary.accuracyRate} başarı oranı ve ortalama ${summary.averageROM}° hareket açıklığı ile üstün form kalitesinde tamamladınız. Eklem stabilitesi hedeflenen biyomekanik aralıktadır.`
          : `${summary.exerciseName} seansını %${summary.accuracyRate} başarı oranıyla tamamladınız. Bir sonraki tekrarlarda omuz ve gövde kompanzasyonunu azaltmaya, hareketin iniş evresini daha kontrollü yapmaya odaklanmanız önerilir.`}
      </p>

      <div className="text-[11px] opacity-80 border-t border-current/20 pt-3 flex items-center gap-2">
        <span>📋</span>
        <span>
          Bu seansın tüm kinematik açı verileri ve tekrar dökümleri fizyoterapistinizin incelemesi için hazırlandı.
        </span>
      </div>
    </div>
  );
}
