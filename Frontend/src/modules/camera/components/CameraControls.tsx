import React from "react";
import { CameraDevice, CameraStatus } from "../types/camera.types";

interface CameraControlsProps {
  status: CameraStatus;
  devices: CameraDevice[];
  selectedDeviceId?: string;
  onToggleCamera: () => void;
  onSelectDevice: (deviceId: string) => void;
}

export function CameraControls({
  status,
  devices,
  selectedDeviceId,
  onToggleCamera,
  onSelectDevice,
}: CameraControlsProps) {
  const isLive = status === "active";

  return (
    <div className="flex flex-wrap items-center justify-between gap-3 p-3 bg-white/90 backdrop-blur rounded-xl border border-slate-200 shadow-sm">
      {/* Device Selector */}
      {devices.length > 1 && (
        <div className="flex items-center gap-2">
          <label htmlFor="camera-select" className="text-xs text-slate-500 font-medium">
            Kamera:
          </label>
          <select
            id="camera-select"
            value={selectedDeviceId || ""}
            onChange={(e) => onSelectDevice(e.target.value)}
            disabled={status === "requesting"}
            className="text-xs border border-slate-300 rounded-lg px-2.5 py-1.5 bg-slate-50 text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {devices.map((device) => (
              <option key={device.deviceId} value={device.deviceId}>
                {device.label}
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Camera Power Button */}
      <button
        onClick={onToggleCamera}
        disabled={status === "requesting"}
        className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-semibold shadow-sm transition-all cursor-pointer ${
          isLive
            ? "bg-red-50 hover:bg-red-100 text-red-600 border border-red-200"
            : "bg-blue-600 hover:bg-blue-700 text-white shadow-blue-100"
        }`}
      >
        <svg
          className="w-4 h-4"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          {isLive ? (
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z M9 10a1 1 0 011-1h4a1 1 0 011 1v4a1 1 0 01-1 1h-4a1 1 0 01-1-1v-4z"
            />
          ) : (
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"
            />
          )}
        </svg>
        {isLive ? "Kamerayı Durdur" : "Kamerayı Başlat"}
      </button>
    </div>
  );
}
