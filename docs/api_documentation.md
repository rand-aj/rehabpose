# REHABPOSE API Documentation

## 1. Overview

The REHABPOSE backend is built with **FastAPI** (`Server/app/main.py`) with CORS enabled for the Next.js frontend (`Frontend/`). REST routes are mounted under the `/api` prefix, and real-time pose/landmark streaming uses WebSocket.

---

## 2. Implemented REST Endpoints

### Health Check
- **`GET /api/health`** — Verifies that the FastAPI backend service is running.
  ```json
  {
    "status": "success",
    "message": "REHABPOSE API is running",
    "service": "backend"
  }
  ```

### Exercises
- **`GET /api/exercises`** — Lists supported flexion exercises (`elbow_flexion`, `shoulder_flexion`).
- **`GET /api/exercises/{exercise_id}`** — Returns metadata, posture instructions, and camera setup guide for an exercise.

### Fixed Thresholds
- **`GET /api/thresholds`** — Lists default fixed biomechanical threshold configurations.
- **`GET /api/thresholds/{exercise_id}`** — Returns default fixed thresholds for a specific exercise.

### Pose Validation & Camera Quality
- **`POST /api/pose/validate`** — Validates incoming 2D landmarks (`LandmarkStreamInput`) for visibility (`>= 0.65`) and required joint presence.
- **`POST /api/camera/validate-quality`** — Evaluates the 5 camera quality criteria (distance, camera angle, lighting, partial occlusion, landmark visibility) from `CameraQualityRequest`.

### Sessions (Ephemeral In-Memory)
- **`POST /api/sessions`** — Creates an active session (`exercise_id`, `calibration_mode`: `"fixed" | "personalized"`, `personalized_target_rom_deg`, `physiotherapist_approved`). Personalized mode requires `physiotherapist_approved: true` and a target ROM between `10°` and `180°`.
- **`GET /api/sessions/{session_id}`** — Returns current session status, calibration progress, repetition count, and frame counts.
- **`POST /api/sessions/{session_id}/process-landmarks`** — Processes a single landmark frame over HTTP and returns updated kinematic features.
- **`POST /api/sessions/{session_id}/end`** — Marks the session as completed and resets temporary calibration/quality buffers.

### Results
- **`GET /api/results/{session_id}`** — Returns aggregated post-session summary (`total_repetitions`, `average_rom_deg`, `average_duration_s`, `calibration_mode`, `target_rom_deg`, `physiotherapist_approved`, `total_frames`, `visibility_warnings_count`, `low_visibility_rejection_rate_pct`, and per-repetition details).

### Evaluation Metrics
- **`POST /api/metrics/classification`** — Computes accuracy, macro precision/recall/F1, and confusion matrix from `y_true` and `y_pred`.
- **`POST /api/metrics/mae`** — Computes Mean Absolute Error (MAE) and sample count from `y_true` and `y_pred`.

---

## 3. WebSocket Endpoint

- **`WS /ws/session/{session_id}`** — Real-time bidirectional streaming for active sessions.
  - Accepted JSON message types:
    - `{"type": "landmarks", "landmarks": [...], "timestamp_ms": ...}` (client-side MediaPipe mode — no raw video sent or stored)
    - `{"type": "frame", "image_base64": "...", "timestamp_ms": ...}` (optional server-side frame mode)
  - Returns live telemetry including `status` (`"calibrating" | "active" | "tracking_lost"`), `calibrated`, `latency_ms`, `detected_side`, `landmarks`, and extracted kinematic `features`.
