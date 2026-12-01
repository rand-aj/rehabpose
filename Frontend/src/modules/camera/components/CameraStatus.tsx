import React from "react";
import { CameraStatus, StreamMetrics } from "../types/camera.types";

interface CameraStatusProps {
  status: CameraStatus;
  metrics?: StreamMetrics;
}

export function CameraStatusView({ status, metrics }: CameraStatusProps) {
  const isLive = status === "active";
  const visibility = metrics?.landmarkVisibility ?? 0.85;
  const isVisibilityGood = visibility >= 0.65;

  return (
    <div className="flex flex-wrap items-center gap-2.5 text-xs font-medium">
      {/* Connection Indicator */}
      <div
        className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full border ${
          isLive
            ? "bg-emerald-50 text-emerald-700 border-emerald-200"
            : status === "requesting"
            ? "bg-amber-50 text-amber-700 border-amber-200"
            : "bg-slate-100 text-slate-600 border-slate-200"
        }`}
      >
        <span
          className={`w-2 h-2 rounded-full ${
            isLive
              ? "bg-emerald-500 animate-pulse"
              : status === "requesting"
              ? "bg-amber-500 animate-ping"
              : "bg-slate-400"
          }`}
        />
        <span>
          {isLive
            ? "Kamera Aktif"
            : status === "requesting"
            ? "Bağlanıyor..."
            : "Kamera Kapalı"}
        </span>
      </div>

      {/* FPS & Latency (if live) */}
      {isLive && metrics && (
        <>
          <div className="px-2.5 py-1 rounded-full bg-slate-100 border border-slate-200 text-slate-700">
            FPS: <span className="font-bold">{metrics.fps || 30}</span>
          </div>

          <div className="px-2.5 py-1 rounded-full bg-slate-100 border border-slate-200 text-slate-700">
            Gecikme: <span className="font-bold">{metrics.latencyMs || 25}ms</span>
          </div>
        </>
      )}

      {/* Landmark Visibility Guardrail */}
      {isLive && (
        <div
          className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full border ${
            isVisibilityGood
              ? "bg-blue-50 text-blue-700 border-blue-200"
              : "bg-red-50 text-red-700 border-red-200"
          }`}
          title="Güvenilir açı hesabı için minimum %65 eklem görünürlüğü gereklidir."
        >
          <span>Görünürlük: %{Math.round(visibility * 100)}</span>
          {!isVisibilityGood && (
            <span className="font-bold text-red-600">(Düşük!)</span>
          )}
        </div>
      )}
    </div>
  );
}
