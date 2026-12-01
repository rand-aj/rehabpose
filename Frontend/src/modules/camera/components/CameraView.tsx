"use client";

import React, { useEffect, useRef, useState } from "react";
import { CameraDevice, CameraStatus, StreamMetrics } from "../types/camera.types";
import { cameraService } from "../services/cameraService";
import { CameraControls } from "./CameraControls";
import { CameraStatusView } from "./CameraStatus";

interface CameraViewProps {
  onStreamReady?: (stream: MediaStream) => void;
  onStreamStop?: () => void;
  autoStart?: boolean;
  showControls?: boolean;
  metrics?: StreamMetrics;
}

export function CameraView({
  onStreamReady,
  onStreamStop,
  autoStart = false,
  showControls = true,
  metrics,
}: CameraViewProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);

  const [status, setStatus] = useState<CameraStatus>("idle");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [devices, setDevices] = useState<CameraDevice[]>([]);
  const [selectedDeviceId, setSelectedDeviceId] = useState<string | undefined>(undefined);

  // Load available devices
  useEffect(() => {
    cameraService.getAvailableCameras().then((devs) => {
      setDevices(devs);
      if (devs.length > 0) {
        setSelectedDeviceId(devs[0].deviceId);
      }
    });

    return () => {
      stopCamera();
    };
  }, []);

  // Auto-start camera if requested
  useEffect(() => {
    if (autoStart && status === "idle") {
      startCamera();
    }
  }, [autoStart, selectedDeviceId]);

  const startCamera = async () => {
    if (!videoRef.current) return;
    setStatus("requesting");
    setErrorMessage(null);

    try {
      const stream = await cameraService.startStream(videoRef.current, {
        deviceId: selectedDeviceId,
        width: 1280,
        height: 720,
      });
      streamRef.current = stream;
      setStatus("active");
      if (onStreamReady) onStreamReady(stream);
    } catch (err: unknown) {
      console.error("Kamera başlatma hatası:", err);
      setStatus("error");
      setErrorMessage(
        err instanceof Error
          ? err.message
          : "Kameraya erişilemedi. Lütfen izinleri kontrol edin."
      );
    }
  };

  const stopCamera = () => {
    cameraService.stopStream(streamRef.current, videoRef.current);
    streamRef.current = null;
    setStatus("stopped");
    if (onStreamStop) onStreamStop();
  };

  const toggleCamera = () => {
    if (status === "active") {
      stopCamera();
    } else {
      startCamera();
    }
  };

  const handleDeviceSelect = (deviceId: string) => {
    setSelectedDeviceId(deviceId);
    if (status === "active") {
      stopCamera();
      setTimeout(() => startCamera(), 200);
    }
  };

  return (
    <div className="w-full flex flex-col gap-3">
      {/* Top Status Header */}
      <div className="flex items-center justify-between">
        <CameraStatusView status={status} metrics={metrics} />
      </div>

      {/* Video Viewport Container */}
      <div className="relative w-full aspect-video bg-slate-900 rounded-2xl overflow-hidden border border-slate-800 shadow-lg flex items-center justify-center">
        <video
          ref={videoRef}
          autoPlay
          playsInline
          muted
          className={`w-full h-full object-cover transform -scale-x-100 ${
            status === "active" ? "block" : "hidden"
          }`}
        />

        {/* Placeholder when not active */}
        {status !== "active" && (
          <div className="text-center p-6 text-slate-400 flex flex-col items-center max-w-sm">
            <div className="w-16 h-16 rounded-full bg-slate-800 flex items-center justify-center mb-4 text-slate-500">
              <svg
                className="w-8 h-8"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={1.5}
                  d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"
                />
              </svg>
            </div>

            {status === "requesting" ? (
              <p className="text-sm font-medium text-slate-300">
                Kamera başlatılıyor, lütfen tarayıcı iznini onaylayın...
              </p>
            ) : errorMessage ? (
              <div className="text-red-400 text-xs bg-red-950/40 border border-red-800/60 p-3 rounded-lg mb-3">
                {errorMessage}
              </div>
            ) : (
              <>
                <p className="text-sm font-medium text-slate-300 mb-1">
                  Kamera Akışı Başlatılmadı
                </p>
                <p className="text-xs text-slate-500 mb-4">
                  Egzersiz analizi ve hareket takibi için kameranızı başlatın.
                </p>
                <button
                  onClick={startCamera}
                  className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-semibold shadow-md transition-colors cursor-pointer"
                >
                  Kamerayı Aç
                </button>
              </>
            )}
          </div>
        )}

        {/* Tracking Guide Overlay (Visual upper body frame indicator) */}
        {status === "active" && (
          <div className="absolute inset-4 pointer-events-none border-2 border-dashed border-white/20 rounded-xl flex items-center justify-center">
            <span className="text-[11px] text-white/50 bg-black/40 px-3 py-1 rounded-full backdrop-blur-sm">
              Lütfen vücudunuzun üst kısmını bu çerçevenin içinde tutun
            </span>
          </div>
        )}
      </div>

      {/* Bottom Controls */}
      {showControls && (
        <CameraControls
          status={status}
          devices={devices}
          selectedDeviceId={selectedDeviceId}
          onToggleCamera={toggleCamera}
          onSelectDevice={handleDeviceSelect}
        />
      )}
    </div>
  );
}
