"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ROUTES } from "@/core/routes";
import { exerciseService } from "@/modules/exercise_selection";
import { CameraView } from "@/modules/camera";
import { CalibrationPhase, PersonalizedCalibrationProfile } from "../types/calibration.types";
import { calibrationService } from "../services/calibrationService";
import { CalibrationStatusStepper } from "./CalibrationStatus";
import { CalibrationResult } from "./CalibrationResult";

export function CalibrationView() {
  const router = useRouter();

  // Selected exercise info
  const selectedExerciseId = exerciseService.getSelectedExercise() || "elbow_flexion";
  const exercise = exerciseService.getExerciseById(selectedExerciseId);

  const [phase, setPhase] = useState<CalibrationPhase>("ready");
  const [countdown, setCountdown] = useState<number>(3);
  const [liveAngle, setLiveAngle] = useState<number>(0);
  const [maxRecordedAngle, setMaxRecordedAngle] = useState<number>(0);
  const [profile, setProfile] = useState<PersonalizedCalibrationProfile | null>(null);

  // Handle countdown
  useEffect(() => {
    let timer: NodeJS.Timeout;
    if (phase === "countdown") {
      if (countdown > 0) {
        timer = setTimeout(() => setCountdown((c) => c - 1), 1000);
      } else {
        setPhase("measuring");
        setMaxRecordedAngle(0);
      }
    }
    return () => clearTimeout(timer);
  }, [phase, countdown]);

  // Simulation / angle recording during measuring phase
  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (phase === "measuring") {
      // Simulates real-time angle stream until MediaPipe socket is wired
      interval = setInterval(() => {
        setLiveAngle((prev) => {
          const step = Math.floor(Math.random() * 4) + 1;
          const next = Math.min((exercise?.standardTargetROM || 135) - 20, prev + step);
          setMaxRecordedAngle((currMax) => Math.max(currMax, next));
          return next;
        });
      }, 150);
    }
    return () => clearInterval(interval);
  }, [phase, exercise]);

  const handleStartCalibration = () => {
    setCountdown(3);
    setPhase("countdown");
    setLiveAngle(0);
  };

  const handleFinishMeasuring = () => {
    const measuredROM = maxRecordedAngle > 30 ? maxRecordedAngle : 95;
    const standardROM = exercise?.standardTargetROM || 135;

    const newProfile: PersonalizedCalibrationProfile = {
      exerciseId: selectedExerciseId,
      exerciseName: exercise?.turkishName || "Dirsek Fleksiyonu",
      measuredMaxROM: measuredROM,
      minAngle: 15,
      maxAngle: 15 + measuredROM,
      standardTargetROM: standardROM,
      approvedTargetROM: measuredROM,
      approvedByTherapist: false,
      timestamp: new Date().toISOString(),
    };

    setProfile(newProfile);
    setPhase("review");
  };

  const handleApprove = (approvedROM: number, notes?: string) => {
    if (!profile) return;
    const finalProfile: PersonalizedCalibrationProfile = {
      ...profile,
      approvedTargetROM: approvedROM,
      approvedByTherapist: true,
      therapistNotes: notes,
    };
    calibrationService.saveProfile(finalProfile);
    router.push(ROUTES.SESSION);
  };

  return (
    <main className="min-h-screen bg-slate-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-5xl mx-auto">
        {/* Navigation */}
        <div className="flex items-center justify-between mb-6">
          <Link
            href={ROUTES.EXERCISES}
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
            Egzersiz Seçimine Dön
          </Link>
          <span className="text-xs font-semibold tracking-wider text-slate-400 uppercase">
            Adım 2 / 3: Kişisel Kalibrasyon
          </span>
        </div>

        {/* Stepper */}
        <CalibrationStatusStepper currentPhase={phase} />

        {/* Dynamic Content based on phase */}
        {phase === "review" && profile ? (
          <CalibrationResult
            profile={profile}
            onApprove={handleApprove}
            onRecalibrate={() => {
              setPhase("ready");
              setLiveAngle(0);
              setMaxRecordedAngle(0);
            }}
          />
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            {/* Left 7 cols: Camera View */}
            <div className="lg:col-span-7">
              <div className="relative">
                <CameraView autoStart={true} showControls={true} />

                {/* Countdown Overlay */}
                {phase === "countdown" && (
                  <div className="absolute inset-0 bg-slate-900/80 backdrop-blur-sm rounded-2xl flex flex-col items-center justify-center text-white z-20">
                    <span className="text-xs font-semibold text-slate-300 uppercase tracking-widest mb-2">
                      Kalibrasyon Başlıyor
                    </span>
                    <span className="text-7xl font-black text-blue-400 animate-bounce">
                      {countdown}
                    </span>
                    <p className="text-xs text-slate-400 mt-4">
                      Lütfen başlangıç pozisyonunuzu alın
                    </p>
                  </div>
                )}
              </div>
            </div>

            {/* Right 5 cols: Instructions & Metrics */}
            <div className="lg:col-span-5 flex flex-col gap-5">
              {/* Instructions Card */}
              <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
                <h3 className="text-base font-bold text-slate-900 mb-2">
                  {exercise?.turkishName || "Egzersiz"} Kalibrasyonu
                </h3>
                <p className="text-xs text-slate-600 leading-relaxed mb-4">
                  Bu aşamada ağrı veya zorlanma hissetmediğiniz maksimum eklem hareket açıklığı (ROM) belirlenecektir.
                </p>

                <div className="space-y-2.5 text-xs text-slate-700 bg-slate-50 p-4 rounded-xl border border-slate-100">
                  <div className="flex items-start gap-2">
                    <span className="font-bold text-blue-600">1.</span>
                    <span>Kolunuzu başlangıç konumuna getirin.</span>
                  </div>
                  <div className="flex items-start gap-2">
                    <span className="font-bold text-blue-600">2.</span>
                    <span>Kolunuzu ağrı hissetmeyeceğiniz en rahat tepe noktaya kadar yavaşça hareket ettirin.</span>
                  </div>
                  <div className="flex items-start gap-2">
                    <span className="font-bold text-blue-600">3.</span>
                    <span>En tepe noktaya ulaştığınızda işlemi tamamlayın.</span>
                  </div>
                </div>
              </div>

              {/* Real-time Angle & ROM Display */}
              <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-semibold text-slate-500">
                    Canlı Eklem Açısı / Kaydedilen Tepe:
                  </span>
                  <span className="text-lg font-black text-blue-600">
                    {liveAngle}°{" "}
                    <span className="text-xs text-slate-400 font-normal">
                      (Maks: {maxRecordedAngle}°)
                    </span>
                  </span>
                </div>

                {/* Gauge bar */}
                <div className="w-full bg-slate-100 h-4 rounded-full overflow-hidden p-0.5 border border-slate-200 mb-2">
                  <div
                    className="h-full bg-gradient-to-r from-blue-500 to-indigo-600 rounded-full transition-all duration-150"
                    style={{
                      width: `${Math.min(100, (liveAngle / (exercise?.standardTargetROM || 135)) * 100)}%`,
                    }}
                  />
                </div>
                <div className="flex justify-between text-[11px] text-slate-400">
                  <span>0°</span>
                  <span>Standart Hedef: {exercise?.standardTargetROM || 135}°</span>
                </div>
              </div>

              {/* Action Buttons */}
              <div>
                {phase === "ready" && (
                  <button
                    onClick={handleStartCalibration}
                    className="w-full py-3.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-sm font-bold shadow-md shadow-blue-200 transition-colors cursor-pointer flex items-center justify-center gap-2"
                  >
                    <span>Ölçümü Başlat</span>
                    <span>→</span>
                  </button>
                )}

                {phase === "measuring" && (
                  <button
                    onClick={handleFinishMeasuring}
                    className="w-full py-3.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-sm font-bold shadow-md shadow-emerald-200 transition-colors cursor-pointer flex items-center justify-center gap-2 animate-pulse"
                  >
                    <span>Ağrısız Maksimum Noktaya Ulaştım (Bitir)</span>
                    <span>✓</span>
                  </button>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}
