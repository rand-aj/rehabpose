"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import { ROUTES } from "@/core/routes";
import "../styles/exercise-session.css";
import { CameraQualityPanel } from "../../camera";
import {
  connectWebSocket,
  createSession,
  endSession,
  sendLandmarks,
} from "../services/exerciseSessionService";
import {
  initPoseLandmarker,
  detectPose,
  disposePoseLandmarker,
} from "../services/poseLandmarkerService";
import type {
  CalibrationMode,
  ExerciseId,
  FeatureExtractionResult,
  LiveSessionFrame,
} from "../types/exercise-session.types";
import { JointAngleDisplay } from "./JointAngleDisplay";
import { MovementFeedback } from "./MovementFeedback";
import { RepetitionCounter } from "./RepetitionCounter";
import { SessionControls } from "./SessionControls";

const FRAME_INTERVAL_MS = 80; // ~12 fps to backend

export function ExerciseSessionView() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const initialExercise =
    searchParams.get("exercise") === "shoulder_flexion"
      ? "shoulder_flexion"
      : "elbow_flexion";
  const [exerciseId, setExerciseId] = useState<ExerciseId>(initialExercise);
  const [calibrationMode, setCalibrationMode] = useState<CalibrationMode>("fixed");
  const [personalizedTargetRom, setPersonalizedTargetRom] = useState<number>(90);
  const [physioApproved, setPhysioApproved] = useState<boolean>(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [lastFrame, setLastFrame] = useState<LiveSessionFrame | null>(null);
  const [features, setFeatures] = useState<FeatureExtractionResult | null>(null);
  const [fps, setFps] = useState<number>(0);
  const [e2eLatencyMs, setE2eLatencyMs] = useState<number>(0);
  const [error, setError] = useState<string | null>(null);
  const [modelLoading, setModelLoading] = useState(false);

  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const frameTimerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const lastFrameAtRef = useRef<number | null>(null);
  const sentTimestampsRef = useRef<number[]>([]);
  // Guard against React Strict Mode double-mount
  const startedRef = useRef(false);

  /* ------------------------------------------------------------------ */
  /* Landmark drawing on visible canvas                                   */
  /* ------------------------------------------------------------------ */
  const drawLandmarks = useCallback(
    (landmarks: LiveSessionFrame["landmarks"]) => {
      const canvas = canvasRef.current;
      const video = videoRef.current;
      if (!canvas || !video || !landmarks) return;

      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      // Connections: simple pairs for body outline
      const connections = [
        [11, 13], [13, 15], // left arm
        [12, 14], [14, 16], // right arm
        [11, 12], [23, 24], // shoulders & hips
        [11, 23], [12, 24], // torso sides
        [23, 25], [25, 27], // left leg
        [24, 26], [26, 28], // right leg
      ];

      const indexed: Record<number, { x: number; y: number }> = {};
      for (const lm of landmarks) {
        if (lm.visibility > 0.4) {
          indexed[lm.index] = {
            x: lm.x * canvas.width,
            y: lm.y * canvas.height,
          };
        }
      }

      ctx.strokeStyle = "rgba(56,189,248,0.8)";
      ctx.lineWidth = 2;
      for (const [a, b] of connections) {
        const pa = indexed[a];
        const pb = indexed[b];
        if (pa && pb) {
          ctx.beginPath();
          ctx.moveTo(pa.x, pa.y);
          ctx.lineTo(pb.x, pb.y);
          ctx.stroke();
        }
      }

      for (const lm of landmarks) {
        if (lm.visibility > 0.4) {
          const x = lm.x * canvas.width;
          const y = lm.y * canvas.height;
          ctx.beginPath();
          ctx.arc(x, y, 4, 0, Math.PI * 2);
          ctx.fillStyle =
            lm.visibility > 0.75 ? "#38bdf8" : "rgba(56,189,248,0.5)";
          ctx.fill();
        }
      }
    },
    []
  );

  /* ------------------------------------------------------------------ */
  /* Handle incoming WebSocket frames                                     */
  /* ------------------------------------------------------------------ */
  const handleFrame = useCallback(
    (frame: LiveSessionFrame) => {
      if (frame.error) {
        sentTimestampsRef.current.shift();
        setError(frame.error);
        return;
      }
      const now = performance.now();
      const sentAt = sentTimestampsRef.current.shift();
      if (sentAt !== undefined) {
        setE2eLatencyMs(Math.round((now - sentAt) * 10) / 10);
      }
      if (lastFrameAtRef.current !== null) {
        const dt = (now - lastFrameAtRef.current) / 1000;
        if (dt > 0) {
          setFps((prev) => (prev === 0 ? Math.round(1 / dt) : Math.round(prev * 0.8 + (1 / dt) * 0.2)));
        }
      }
      lastFrameAtRef.current = now;
      setLastFrame(frame);
      if (frame.features) setFeatures(frame.features);
      if (frame.landmarks) drawLandmarks(frame.landmarks);
    },
    [drawLandmarks]
  );

  /* ------------------------------------------------------------------ */
  /* Start session                                                        */
  /* ------------------------------------------------------------------ */
  const handleStart = useCallback(async () => {
    if (startedRef.current) return;
    if (calibrationMode === "personalized" && !physioApproved) {
      setError("Kişiselleştirilmiş ROM hedefi için fizyoterapist onayı işaretlenmelidir.");
      return;
    }
    startedRef.current = true;
    sentTimestampsRef.current = [];
    lastFrameAtRef.current = null;

    setError(null);
    try {
      setModelLoading(true);
      await initPoseLandmarker();
      setModelLoading(false);

      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480, facingMode: "user" },
        audio: false,
      });
      streamRef.current = stream;
      setIsStreaming(true);

      const video = videoRef.current;
      if (video) {
        video.srcObject = stream;
        video.onloadedmetadata = () => {
          video.play().catch(() => {});
        };
      }

      const session = await createSession(exerciseId, {
        calibrationMode,
        personalizedTargetRomDeg: personalizedTargetRom,
        physiotherapistApproved: physioApproved,
      });
      setSessionId(session.session_id);

      const ws = connectWebSocket(
        session.session_id,
        handleFrame,
        () => {
          console.warn("WebSocket closed unexpectedly");
        }
      );
      wsRef.current = ws;

      const startLoop = () => {
        if (!video || frameTimerRef.current) return;

        frameTimerRef.current = setInterval(() => {
          if (
            !video ||
            video.readyState < 2 ||
            video.videoWidth === 0 ||
            video.paused
          )
            return;
          if (ws.readyState !== WebSocket.OPEN) return;

          const now = performance.now();
          const landmarks = detectPose(video, now);
          if (sentTimestampsRef.current.length >= 5) {
            sentTimestampsRef.current.shift();
          }
          sentTimestampsRef.current.push(now);
          if (landmarks && landmarks.length > 0) {
            drawLandmarks(landmarks);
            sendLandmarks(ws, landmarks, now);
          } else {
            if (canvasRef.current) {
              const ctx = canvasRef.current.getContext("2d");
              ctx?.clearRect(0, 0, canvasRef.current.width, canvasRef.current.height);
            }
            sendLandmarks(ws, [], now);
          }
        }, FRAME_INTERVAL_MS);
      };

      if (ws.readyState === WebSocket.OPEN) {
        startLoop();
      } else {
        ws.addEventListener("open", startLoop);
      }
    } catch (err) {
      startedRef.current = false;
      setModelLoading(false);
      streamRef.current?.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
      setIsStreaming(false);
      const msg = err instanceof Error ? err.message : String(err);
      setError(`Başlatılamadı: ${msg}`);
    }
  }, [exerciseId, calibrationMode, personalizedTargetRom, physioApproved, handleFrame, drawLandmarks]);

  /* ------------------------------------------------------------------ */
  /* End session                                                          */
  /* ------------------------------------------------------------------ */
  const handleEnd = useCallback(async () => {
    if (frameTimerRef.current) {
      clearInterval(frameTimerRef.current);
      frameTimerRef.current = null;
    }
    wsRef.current?.close();
    wsRef.current = null;

    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
    if (videoRef.current) videoRef.current.srcObject = null;

    const endedSessionId = sessionId;
    if (endedSessionId) {
      try {
        await endSession(endedSessionId);
      } catch {
        // non-critical
      }
    }

    startedRef.current = false;
    setIsStreaming(false);
    setSessionId(null);
    setLastFrame(null);
    setFeatures(null);
    setFps(0);
    setE2eLatencyMs(0);

    const canvas = canvasRef.current;
    if (canvas) {
      const ctx = canvas.getContext("2d");
      ctx?.clearRect(0, 0, canvas.width, canvas.height);
    }

    if (endedSessionId) {
      router.push(`${ROUTES.RESULTS}?sessionId=${endedSessionId}`);
    }
  }, [sessionId, router]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (frameTimerRef.current) clearInterval(frameTimerRef.current);
      wsRef.current?.close();
      streamRef.current?.getTracks().forEach((t) => t.stop());
      disposePoseLandmarker();
    };
  }, []);

  /* ------------------------------------------------------------------ */
  /* Status label                                                         */
  /* ------------------------------------------------------------------ */
  const statusLabel = lastFrame
    ? lastFrame.status === "calibrating"
      ? "calibrating"
      : lastFrame.status === "active"
      ? "active"
      : "lost"
    : isStreaming
    ? "idle"
    : "idle";

  const statusText =
    statusLabel === "calibrating"
      ? "Kalibre Ediliyor…"
      : statusLabel === "active"
      ? "Canlı"
      : statusLabel === "lost"
      ? lastFrame?.calibrated
        ? "Pozisyon Kaybedildi"
        : "Vücut Noktaları Bekleniyor…"
      : "Hazır";

  const calibPct =
    lastFrame && lastFrame.status === "calibrating"
      ? Math.min(
          100,
          ((lastFrame.calibration_frames_collected ?? 0) /
            (lastFrame.calibration_frames_required ?? 8)) *
            100
        )
      : 0;

  /* ------------------------------------------------------------------ */
  /* Render                                                               */
  /* ------------------------------------------------------------------ */
  return (
    <div className="session-layout">
      {/* Header */}
      <header className="session-header">
        <h1>REHABPOSE — Canlı Seans</h1>
        {lastFrame && (
          <div style={{ display: "flex", gap: "0.9rem", fontSize: "0.72rem", color: "#94a3b8" }}>
            <span>FPS: {fps}</span>
            <span>Sunucu: {lastFrame.latency_ms} ms</span>
            <span>Uçtan Uca: {e2eLatencyMs} ms</span>
          </div>
        )}
      </header>

      <div className="session-body">
        {/* Camera */}
        <div className="camera-area">
          {!isStreaming && !modelLoading && (
            <div className="camera-placeholder">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 10.5l4.72-4.72a.75.75 0 011.28.53v11.38a.75.75 0 01-1.28.53l-4.72-4.72M12 18.75H4.5a2.25 2.25 0 01-2.25-2.25V7.5A2.25 2.25 0 014.5 5.25H12a2.25 2.25 0 012.25 2.25v9A2.25 2.25 0 0112 18.75z" />
              </svg>
              <span>Başlamak için Kamerayı Başlat&apos;a basın</span>
            </div>
          )}

          {modelLoading && (
            <div className="camera-placeholder">
              <div style={{ textAlign: "center" }}>
                <div style={{ fontSize: "1.2rem", marginBottom: "0.5rem" }}>⏳</div>
                <span>Poz Algılama Modeli Yükleniyor...</span>
              </div>
            </div>
          )}

          <video
            ref={videoRef}
            className="camera-video"
            autoPlay
            muted
            playsInline
            style={{ display: isStreaming ? "block" : "none" }}
          />
          <canvas ref={canvasRef} className="camera-canvas" />

          {/* Status badge */}
          {isStreaming && (
            <div className="status-overlay">
              <span className={`status-badge ${statusLabel}`}>
                {statusLabel === "active" && <span className="status-dot" />}
                {statusText}
              </span>
              {lastFrame?.detected_side &&
                lastFrame.detected_side !== "unknown" &&
                lastFrame.status === "active" && (
                  <span className="side-chip">
                    {lastFrame.detected_side === "right" ? "Sağ Kol" : "Sol Kol"}
                  </span>
                )}
            </div>
          )}

          {/* Soft bottom toast warning (does not overlap status badge) */}
          {isStreaming && lastFrame?.warning_message && (
            <div className="camera-alert-toast" role="status">
              <span className="camera-alert-icon">⚠</span>
              <span>{lastFrame.warning_message}</span>
            </div>
          )}

          {/* Calibration progress bar */}
          {lastFrame?.status === "calibrating" && (
            <div className="calibration-bar-wrap">
              <div className="calibration-bar-label">
                Kalibre Ediliyor ({lastFrame.calibration_frames_collected ?? 0}/
                {lastFrame.calibration_frames_required ?? 8})
              </div>
              <div className="calibration-bar-bg">
                <div
                  className="calibration-bar-fill"
                  style={{ width: `${calibPct}%` }}
                />
              </div>
            </div>
          )}
        </div>

        {/* Side panel */}
        <aside className="side-panel">
          {/* Reps */}
          <RepetitionCounter features={features} />

          {/* Joint Angle */}
          <JointAngleDisplay features={features} />

          {/* ROM */}
          <div className="feature-card">
            <div className="feature-label">Hareket Açıklığı (ROM)</div>
            <div className="feature-value">
              {Math.round(features?.rom_deg ?? 0)}
              <span className="feature-unit">°</span>
            </div>
            <div className="rom-row" style={{ marginTop: "0.4rem" }}>
              <div className="rom-mini">
                <div className="feature-sub">Min</div>
                <div className="feature-value" style={{ fontSize: "1rem", color: "#94a3b8" }}>
                  {Math.round(features?.min_angle_deg ?? 0)}°
                </div>
              </div>
              <div className="rom-mini">
                <div className="feature-sub">Maks</div>
                <div className="feature-value" style={{ fontSize: "1rem", color: "#94a3b8" }}>
                  {Math.round(features?.max_angle_deg ?? 0)}°
                </div>
              </div>
            </div>
          </div>

          {/* Angular Velocity */}
          <div className="feature-card">
            <div className="feature-label">Açısal Hız</div>
            <div className="feature-value">
              {Math.round(features?.angular_speed_deg_s ?? 0)}
              <span className="feature-unit">°/sn</span>
            </div>
            <div className="feature-sub">
              {!features || (features.angular_speed_deg_s ?? 0) < 5
                ? "Hareketsiz"
                : "Hareket halinde"}
            </div>
          </div>

          {/* Movement Duration */}
          <div className="feature-card">
            <div className="feature-label">Hareket Süresi</div>
            <div className="feature-value">
              {(features?.movement_duration_s ?? 0).toFixed(1)}
              <span className="feature-unit">sn</span>
            </div>
            {features && features.last_completed_duration_s > 0 && (
              <div className="feature-sub">
                Son tekrar: {features.last_completed_duration_s.toFixed(1)} sn
              </div>
            )}
          </div>

          {/* Camera Quality Alerts (shown only when requirements are not met) */}
          {lastFrame?.status === "tracking_lost" &&
            lastFrame.camera_quality &&
            !lastFrame.camera_quality.can_start_exercise && (
              <CameraQualityPanel report={lastFrame.camera_quality} />
            )}

          {/* Compensatory Movement & Exercise Form Alert */}
          <MovementFeedback
            compensatory={features?.compensatory ?? null}
            exerciseMatch={features?.exercise_match ?? true}
            feedbackMessage={features?.feedback_message ?? null}
          />

          {/* Calibration Mode Selection (Fixed vs Personalized with Physiotherapist Approval) */}
          <div className="feature-card">
            <div className="feature-label">Kalibrasyon ve Hedef ROM</div>
            <div style={{ display: "flex", gap: "0.4rem", marginTop: "0.4rem" }}>
              <button
                type="button"
                disabled={isStreaming}
                onClick={() => setCalibrationMode("fixed")}
                style={{
                  flex: 1,
                  padding: "0.4rem 0.5rem",
                  borderRadius: "0.5rem",
                  fontSize: "0.75rem",
                  fontWeight: 600,
                  border: "1px solid",
                  borderColor: calibrationMode === "fixed" ? "#38bdf8" : "#334155",
                  background: calibrationMode === "fixed" ? "rgba(56,189,248,0.18)" : "transparent",
                  color: calibrationMode === "fixed" ? "#e0f2fe" : "#94a3b8",
                  cursor: isStreaming ? "not-allowed" : "pointer",
                }}
              >
                Sabit Eşik
              </button>
              <button
                type="button"
                disabled={isStreaming}
                onClick={() => setCalibrationMode("personalized")}
                style={{
                  flex: 1,
                  padding: "0.4rem 0.5rem",
                  borderRadius: "0.5rem",
                  fontSize: "0.75rem",
                  fontWeight: 600,
                  border: "1px solid",
                  borderColor: calibrationMode === "personalized" ? "#38bdf8" : "#334155",
                  background: calibrationMode === "personalized" ? "rgba(56,189,248,0.18)" : "transparent",
                  color: calibrationMode === "personalized" ? "#e0f2fe" : "#94a3b8",
                  cursor: isStreaming ? "not-allowed" : "pointer",
                }}
              >
                Kişiye Özel
              </button>
            </div>

            {calibrationMode === "fixed" ? (
              <div className="feature-sub" style={{ marginTop: "0.45rem" }}>
                Standart hedef ROM: {exerciseId === "elbow_flexion" ? "105°" : "125°"}
              </div>
            ) : (
              <div style={{ marginTop: "0.55rem", display: "flex", flexDirection: "column", gap: "0.45rem" }}>
                <label style={{ fontSize: "0.72rem", color: "#cbd5e1" }}>
                  Fizyoterapist Onaylı Hedef ROM (°)
                  <input
                    type="number"
                    min={10}
                    max={180}
                    disabled={isStreaming}
                    value={personalizedTargetRom}
                    onChange={(e) => setPersonalizedTargetRom(Number(e.target.value))}
                    style={{
                      width: "100%",
                      marginTop: "0.25rem",
                      padding: "0.35rem 0.5rem",
                      borderRadius: "0.4rem",
                      border: "1px solid #334155",
                      background: "#0f172a",
                      color: "#f8fafc",
                      fontSize: "0.8rem",
                    }}
                  />
                </label>
                <label style={{ display: "flex", alignItems: "center", gap: "0.4rem", fontSize: "0.72rem", color: "#cbd5e1", cursor: isStreaming ? "not-allowed" : "pointer" }}>
                  <input
                    type="checkbox"
                    disabled={isStreaming}
                    checked={physioApproved}
                    onChange={(e) => setPhysioApproved(e.target.checked)}
                  />
                  <span>Fizyoterapist onayı alındı</span>
                </label>
              </div>
            )}
          </div>

          {/* Controls */}
          <SessionControls
            exerciseId={exerciseId}
            isStreaming={isStreaming}
            onExerciseChange={setExerciseId}
            onStart={handleStart}
            onEnd={handleEnd}
          />

          {/* Error */}
          {error && (
            <div
              style={{
                background: "rgba(239,68,68,0.15)",
                border: "1px solid rgba(239,68,68,0.4)",
                borderRadius: "8px",
                padding: "0.6rem",
                fontSize: "0.75rem",
                color: "#fca5a5",
              }}
            >
              {error}
            </div>
          )}
        </aside>
      </div>
    </div>
  );
}
