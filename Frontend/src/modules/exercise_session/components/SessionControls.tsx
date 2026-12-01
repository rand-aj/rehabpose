import React from "react";

interface SessionControlsProps {
  isPaused: boolean;
  onTogglePause: () => void;
  onFinishSession: () => void;
}

export function SessionControls({
  isPaused,
  onTogglePause,
  onFinishSession,
}: SessionControlsProps) {
  return (
    <div className="flex items-center justify-between gap-3 bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
      <button
        onClick={onTogglePause}
        className="px-4 py-2.5 rounded-xl border border-slate-300 text-slate-700 hover:bg-slate-50 text-xs font-semibold transition-colors cursor-pointer flex items-center gap-1.5"
      >
        <span>{isPaused ? "▶ Devam Et" : "⏸ Duraklat"}</span>
      </button>

      <button
        onClick={onFinishSession}
        className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold shadow-md shadow-blue-200 transition-colors cursor-pointer flex items-center gap-2"
      >
        <span>Seansı Tamamla ve Sonuçları Gör</span>
        <span>→</span>
      </button>
    </div>
  );
}
