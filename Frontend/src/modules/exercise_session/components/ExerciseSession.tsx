"use client";

import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ROUTES } from "@/core/routes";
import { exerciseService } from "@/modules/exercise_selection";
import { calibrationService } from "@/modules/calibration";
import { CameraView } from "@/modules/camera";
import { RepetitionData, RepetitionStatus } from "../types/exercise-session.types";
import { exerciseSessionService } from "../services/exerciseSessionService";
import { JointAngleDisplay } from "./JointAngleDisplay";
import { RepetitionCounter } from "./RepetitionCounter";
import { MovementFeedback } from "./MovementFeedback";
import { SessionControls } from "./SessionControls";

export function ExerciseSessionView() {
  const router = useRouter();

  const selectedExerciseId = exerciseService.getSelectedExercise() || "elbow_flexion";
  const exercise = exerciseService.getExerciseById(selectedExerciseId);
  const calibrationProfile = calibrationService.getProfile();

  // Reference Target ROM: Use calibrated approved target if available, otherwise standard
  const targetROM =
    calibrationProfile?.exerciseId === selectedExerciseId &&
    calibrationProfile?.approvedByTherapist
      ? calibrationProfile.approvedTargetROM
      : exercise?.standardTargetROM || 135;

  const targetReps = 5;

  // Session States
  const [currentAngle, setCurrentAngle] = useState<number>(0);
  const [isPeakReached, setIsPeakReached] = useState<boolean>(false);
  const [isPaused, setIsPaused] = useState<boolean>(false);
  const [repetitions, setRepetitions] = useState<RepetitionData[]>([]);
  const [feedback, setFeedback] = useState<{
    message: string;
    type: "info" | "success" | "warning" | "error";
    compensations?: string[];
  }>({
    message: "Harekete başlamak için kolunuzu yavaşça yukarı doğru bükün.",
    type: "info",
  });

  const sessionStartTime = useRef<number>(Date.now());
  const movementPhase = useRef<"idle" | "ascending" | "peak" | "descending">("idle");
  const repPeakAngle = useRef<number>(0);

  // Active Exercise Cycle Simulation (State Machine: Ascending -> Peak -> Descending -> Return)
  useEffect(() => {
    if (isPaused || repetitions.length >= targetReps) return;

    const interval = setInterval(() => {
      setCurrentAngle((prev) => {
        let next = prev;

        if (movementPhase.current === "idle" || movementPhase.current === "ascending") {
          movementPhase.current = "ascending";
          next = prev + Math.floor(Math.random() * 5) + 3;

          if (next >= targetROM * 0.95) {
            movementPhase.current = "peak";
            setIsPeakReached(true);
            setFeedback({
              message: "Mükemmel tepe açısı! Şimdi yavaş ve kontrollü şekilde başlangıç konumuna dönün.",
              type: "success",
            });
          } else {
            setFeedback({
              message: "Hareketi sürdürün, hedef açıya yaklaşıyorsunuz...",
              type: "info",
            });
          }
        } else if (movementPhase.current === "peak" || movementPhase.current === "descending") {
          movementPhase.current = "descending";
          next = Math.max(0, prev - (Math.floor(Math.random() * 5) + 4));

          if (next <= 15) {
            // Movement completed - State machine registers repetition
            const achieved = Math.max(repPeakAngle.current, targetROM);
            const isCorrect = achieved >= targetROM * 0.9;
            const status: RepetitionStatus = isCorrect ? "Correct" : "Incorrect";

            const newRep: RepetitionData = {
              repNumber: repetitions.length + 1,
              status,
              achievedROM: achieved,
              targetROM,
              durationSeconds: 3.5,
              compensatoryMovements: isCorrect ? [] : ["Hafif gövde salınımı"],
              feedbackMessage: isCorrect
                ? "Başarılı ve kontrollü tekrar!"
                : "Hedef açıya tam ulaşılamadı veya form bozuldu.",
              timestamp: new Date().toLocaleTimeString("tr-TR"),
            };

            setRepetitions((prevReps) => [...prevReps, newRep]);
            movementPhase.current = "idle";
            setIsPeakReached(false);
            repPeakAngle.current = 0;
            return 0;
          }
        }

        repPeakAngle.current = Math.max(repPeakAngle.current, next);
        return next;
      });
    }, 120);

    return () => clearInterval(interval);
  }, [isPaused, repetitions, targetROM, targetReps]);

  // Finish session
  const handleFinishSession = () => {
    const duration = Math.round((Date.now() - sessionStartTime.current) / 1000);
    const summary = exerciseSessionService.calculateSummary(
      `session_${Date.now()}`,
      selectedExerciseId,
      exercise?.turkishName || "Rehabilitasyon Egzersizi",
      calibrationProfile ? "personalized" : "fixed",
      targetROM,
      repetitions,
      duration
    );

    exerciseSessionService.saveSessionResult(summary);
    router.push(ROUTES.RESULTS);
  };

  // Auto finish after 5 reps
  useEffect(() => {
    if (repetitions.length >= targetReps) {
      setTimeout(() => {
        handleFinishSession();
      }, 1500);
    }
  }, [repetitions.length]);

  const correctCount = repetitions.filter((r) => r.status === "Correct").length;
  const incorrectCount = repetitions.filter((r) => r.status === "Incorrect").length;
  const incompleteCount = repetitions.filter((r) => r.status === "Incomplete").length;

  return (
    <main className="min-h-screen bg-slate-50 py-6 px-4 sm:px-6 lg:px-8">
      <div className="max-w-6xl mx-auto">
        {/* Top bar */}
        <div className="flex items-center justify-between mb-5">
          <div className="flex items-center gap-3">
            <Link
              href={ROUTES.EXERCISES}
              className="text-slate-400 hover:text-slate-700 transition-colors"
            >
              ← Çıkış
            </Link>
            <h1 className="text-xl font-extrabold text-slate-900">
              {exercise?.turkishName || "Egzersiz Seansı"}
            </h1>
            <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-blue-100 text-blue-800">
              {calibrationProfile?.approvedByTherapist
                ? "Kişisel Kalibrasyonlu"
                : "Standart Eşik"}
            </span>
          </div>

          <span className="text-xs font-semibold text-slate-400">
            Adım 3 / 3: Canlı Değerlendirme
          </span>
        </div>

        {/* 2-Column Live Session Workspace */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left Column: Camera Feed */}
          <div className="lg:col-span-7">
            <CameraView autoStart={true} showControls={false} />
          </div>

          {/* Right Column: Gauges, Repetitions, Feedback */}
          <div className="lg:col-span-5 flex flex-col gap-4">
            {/* Live Angle Display */}
            <JointAngleDisplay
              currentAngle={currentAngle}
              targetROM={targetROM}
              isPeakReached={isPeakReached}
            />

            {/* Rep Counter */}
            <RepetitionCounter
              currentRep={repetitions.length}
              targetReps={targetReps}
              correctCount={correctCount}
              incorrectCount={incorrectCount}
              incompleteCount={incompleteCount}
            />

            {/* Movement Feedback */}
            <MovementFeedback
              message={feedback.message}
              type={feedback.type}
              compensations={feedback.compensations}
            />

            {/* Session Controls */}
            <SessionControls
              isPaused={isPaused}
              onTogglePause={() => setIsPaused((p) => !p)}
              onFinishSession={handleFinishSession}
            />
          </div>
        </div>
      </div>
    </main>
  );
}

export { ExerciseSessionView as ExerciseSession };
