# RehabPose

Real-time rehabilitation exercise pose estimation, calibration, and movement evaluation platform (TÜBİTAK 2209-A).

> **Scope Note:** The live 2D MediaPipe rule-based prototype and the 3D Kinect Random Forest model (IntelliRehabDS) are developed and evaluated independently.

## Project Structure

- `Frontend/` — Next.js 16 + React 19 frontend (exercise selection, instructions, live MediaPipe session, fixed/personalized calibration, results summary)
- `Server/` — Python FastAPI backend (WebSocket landmark processing, feature extraction, 5-criteria camera quality validation, rule-based evaluation, 3D Random Forest training & inference)
- `models/random_forest/` — Trained 3D Random Forest model (`random_forest.joblib`), evaluation metadata (`model_metadata.json`), and Turkish documentation (`README.md`)
- `docs/` — Proposal, architecture, methodology, clinical meeting form, and final presentation

See [ARCHITECTURE.md](./ARCHITECTURE.md) for system design details.

## Getting Started

### 1. Backend (`Server/`)

```powershell
cd Server
# Activate virtual environment (Windows PowerShell)
.\.venv\Scripts\Activate.ps1
# Install dependencies
pip install -r requirements.txt
# Copy environment variables (if .env does not exist yet)
copy .env.example .env
# Start the API server
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Health check: `http://127.0.0.1:8000/api/health`

### 2. Frontend (`Frontend/`)

```powershell
cd Frontend
npm install
# Copy environment variables (if .env.local does not exist yet)
copy .env.example .env.local
# Start the development server (port 3001)
npm run dev
```

Frontend URL: `http://localhost:3001`

## Reproducing Experiments & Tests

### 3D Random Forest Training & Evaluation (IntelliRehabDS)
Requires `SkeletonData/SkeletonData/Simplified` in the repository root:

```powershell
cd Server
.\.venv\Scripts\python.exe train_rf.py
```

Outputs are saved to `models/random_forest/trained/random_forest.joblib` and `models/random_forest/metadata/model_metadata.json`.

### 2D Technical Benchmark & Manual Session MAE

```powershell
cd Server
.\.venv\Scripts\python.exe benchmark_2d.py
# Or compute MAE with manual session counts:
.\.venv\Scripts\python.exe benchmark_2d.py --y-true 5 8 10 --y-pred 5 8 9
```

### Automated Backend Test Suite

```powershell
cd Server
.\.venv\Scripts\python.exe -m pytest -v
```
