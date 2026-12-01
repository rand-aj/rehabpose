import React from "react";

interface JointAngleDisplayProps {
  currentAngle: number;
  targetROM: number;
  isPeakReached: boolean;
}

export function JointAngleDisplay({
  currentAngle,
  targetROM,
  isPeakReached,
}: JointAngleDisplayProps) {
  const percentage = Math.min(100, Math.round((currentAngle / targetROM) * 100));

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
          Anlık Eklem Açısı
        </span>
        <span
          className={`text-xs px-2.5 py-0.5 rounded-full font-bold ${
            isPeakReached
              ? "bg-emerald-100 text-emerald-800 animate-pulse"
              : "bg-blue-50 text-blue-700"
          }`}
        >
          {isPeakReached ? "Hedef Açıya Ulaşıldı!" : `%${percentage} Tamamlandı`}
        </span>
      </div>

      <div className="flex items-baseline gap-2 mb-3">
        <span className="text-4xl font-black text-slate-900 tracking-tight">
          {currentAngle}°
        </span>
        <span className="text-xs text-slate-400 font-medium">
          / Hedef Eşik: {targetROM}°
        </span>
      </div>

      {/* Progress Bar */}
      <div className="w-full bg-slate-100 h-3.5 rounded-full overflow-hidden p-0.5 border border-slate-200">
        <div
          className={`h-full rounded-full transition-all duration-100 ${
            isPeakReached
              ? "bg-emerald-500"
              : percentage > 70
              ? "bg-blue-600"
              : "bg-indigo-500"
          }`}
          style={{ width: `${percentage}%` }}
        />
      </div>

      <div className="flex justify-between text-[11px] text-slate-400 mt-2">
        <span>0° (Başlangıç)</span>
        <span>Hedef: {targetROM}°</span>
      </div>
    </div>
  );
}
