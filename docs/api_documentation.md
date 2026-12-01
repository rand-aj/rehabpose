# REHABPOSE API Documentation

## 1. Overview

The REHABPOSE backend is built with **FastAPI** (`Backend/app/main.py`) with CORS enabled for the Next.js frontend (`Frontend/`). All API routes are mounted under the `/api` prefix.

Interactive OpenAPI documentation is available live at `http://127.0.0.1:8000/docs` (Swagger UI) and `http://127.0.0.1:8000/redoc`.

---

## 2. Implemented Endpoints

### 2.1 Core Health Check
- **Endpoint:** `GET /api/health`
- **Description:** Verifies that the FastAPI backend service is active.
- **Response (`200 OK`):**
  ```json
  {
    "status": "success",
    "message": "REHABPOSE API is running",
    "service": "backend"
  }
  ```

---

### 2.2 Pose Estimation Module (`pose_estimation`)

#### A. Pose Landmarker Status
- **Endpoint:** `GET /api/pose/status`
- **Description:** Returns the active model asset path and default landmark visibility threshold.
- **Response (`200 OK`):**
  ```json
  {
    "status": "active",
    "model_path": "models/pose_estimation/pose_landmarker_lite.task",
    "default_min_visibility": 0.65,
    "supported_landmarks": 33
  }
  ```

#### B. Estimate Pose from Base64 Image
- **Endpoint:** `POST /api/pose/estimate`
- **Description:** Decodes an in-memory Base64 image and extracts 33 body landmarks via MediaPipe Tasks API.
- **Request Body (`application/json`):**
  ```json
  {
    "image_base64": "<base64_string_or_data_url>",
    "min_visibility": 0.65
  }
  ```
- **Response (`200 OK`):**
  ```json
  {
    "detected": true,
    "landmarks_count": 33,
    "landmarks": [
      {
        "id": 11,
        "name": "LEFT_SHOULDER",
        "x": 0.8552,
        "y": 0.7114,
        "z": -1.0794,
        "visibility": 0.9999,
        "presence": 1.0,
        "is_visible": true
      }
    ],
    "min_visibility_threshold": 0.65,
    "all_required_visible": true,
    "warning_message": null,
    "latency_ms": 51.4
  }
  ```

#### C. Estimate Pose from Raw Binary Bytes
- **Endpoint:** `POST /api/pose/estimate-raw?min_visibility=0.65`
- **Description:** Decodes raw binary image bytes (JPEG/PNG/WebP) directly from the request body in-memory.

---

### 2.3 Feature Extraction Module (`feature_extraction`)

#### A. Calculate Kinematic Joint Angles & 2D Compensations
- **Endpoint:** `POST /api/features/calculate-angles`
- **Description:** Computes internal and clinical flexion angles (accounting for camera aspect ratio) and flags 2D compensatory movements (trunk lateral tilt, shoulder elevation, early elbow flexion).
- **Request Body (`application/json`):**
  ```json
  {
    "landmarks": [...],
    "exercise_type": "elbow_flexion",
    "side": "right",
    "aspect_ratio": 1.778,
    "image_width": 1280,
    "image_height": 720,
    "timestamp": 1700000000.5,
    "min_visibility_threshold": 0.65
  }
  ```
- **Response (`200 OK`):**
  ```json
  {
    "timestamp": 1700000000.5,
    "exercise_type": "elbow_flexion",
    "side": "right",
    "primary_joint_angle": {
      "joint_name": "elbow",
      "side": "right",
      "internal_angle": 45.2,
      "flexion_angle": 134.8,
      "is_reliable": true,
      "min_visibility": 0.95,
      "warning_message": null
    },
    "compensations": {
      "trunk_lateral_tilt_deg": 3.2,
      "is_trunk_compensating": false,
      "shoulder_elevation_deg": 4.1,
      "is_shoulder_elevating": false,
      "elbow_early_flexion_deg": null,
      "is_elbow_early_flexing": false,
      "detected_compensations": []
    },
    "aspect_ratio_applied": 1.778
  }
  ```

#### B. Calculate Angular Velocity & ROM
- **Endpoint:** `POST /api/features/angular-velocity`
- **Description:** Computes instantaneous angular velocity ($|\Delta\theta| / \Delta t$) and Range of Motion ($\theta_{\max} - \theta_{\min}$).
- **Request Body (`application/json`):**
  ```json
  {
    "current_angle": 120.0,
    "previous_angle": 60.0,
    "current_timestamp": 2.0,
    "previous_timestamp": 1.0,
    "min_angle_observed": 15.0,
    "max_angle_observed": 125.0
  }
  ```
- **Response (`200 OK`):**
  ```json
  {
    "angular_velocity": 60.0,
    "delta_angle": 60.0,
    "delta_time": 1.0,
    "range_of_motion": 110.0
  }
  ```

---

## 3. Remaining Modules Pipeline

| Module | Status | Planned Responsibility |
| :--- | :---: | :--- |
| `rule_based_evaluation` | In Progress | State Machine repetition counter (`Start` $\to$ `Peak` $\to$ `Return`), classification into `Correct`, `Incorrect`, or `Incomplete`. |
| `calibration` | Pending | Baseline Personalized ROM calibration & therapist approval endpoints. |
| `fixed_thresholds` | Pending | Standardized biomechanical threshold configurations. |
| `sessions` | Pending | Ephemeral in-memory session management. |
| `results` | Pending | Post-session aggregation. |
| `machine_learning` | Pending | IntelliRehabDS 3D Random Forest training & evaluation. |
