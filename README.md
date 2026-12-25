# CloudPulse-AI — Autonomous Cloud Performance Optimizer

A full-stack telemetry monitoring, anomaly detection, causal root-cause analysis, probabilistic forecasting, FinOps cost-optimization, and closed-loop self-healing platform built with **FastAPI**, **scikit-learn**, and **React 19 + Vite**.

---

## What It Does

CloudPulse-AI continuously collects live system and process telemetry (alongside simulated multi-node cloud cluster nodes), detects performance anomalies and resource bottlenecks, explains root causes via a causal dependency graph, forecasts resource exhaustion, estimates cloud right-sizing savings, and optionally executes automated remediation actions.

### Core Capabilities

- **Live Telemetry & Multi-Node Cluster View (`collector.py`, `cluster_manager.py`)**: Streams real-time CPU, memory, disk, network, and per-process metrics via `psutil`, with browser tab/helper disambiguation and multi-node switching.
- **ML Anomaly Detection & Causal AI (`ml_engine.py`)**:
  - Multivariate anomaly scoring using `IsolationForest` plus 2D decision-boundary coordinates.
  - SHAP-inspired Explainable AI (XAI) feature attribution.
  - Dynamic Causal Directed Acyclic Graph (DAG) discovery linking metric cascades.
- **Probabilistic Forecasting (`forecaster.py`)**: Uses Bayesian Polynomial Ridge Regression (`BayesianRidge` + `PolynomialFeatures`, `degree=2`) to project resource trajectories and 95% Bayesian credible intervals.
- **FinOps Right-Sizing (`ml_engine.py`, `FinOpsCard.jsx`)**: Evaluates cluster utilization efficiency and estimates potential cloud spend savings.
- **Autonomous Self-Healing & Diagnostics (`analytics_engine.py`)**:
  - Identifies bottleneck root causes and long-idle high-memory applications.
  - Protects OS-critical kernel/system processes (`SYSTEM_CRITICAL_NAMES`) from remediation.
  - Supports manual remediation, closed-loop autopilot mode, incident audit logging, and outgoing webhook alerts.
- **Workload Stress Sandbox (`simulator.py`)**: Injects synthetic `cpu_spike`, `memory_leak`, `disk_bloat`, and `network_flood` workloads for live testing.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend API** | Python, FastAPI (`>=0.100.0`), Uvicorn (`>=0.22.0`), Pydantic (`>=2.0.0`) |
| **Telemetry & ML** | `psutil` (`>=5.9.0`), `numpy` (`>=1.24.0`), `scikit-learn` (`>=1.2.0` — `IsolationForest`, `BayesianRidge`, `PolynomialFeatures`) |
| **Frontend UI** | React (`^19.2.8`), Vite (`^8.2.2`), `lucide-react` (`^1.39.0`), CSS |
| **Linting & Tooling** | `oxlint` (`^1.79.0`), `@vitejs/plugin-react` |

---

## Project Structure

```text
cloud-performance-optimizer/
├── backend/
│   ├── app.py                # FastAPI application and REST API endpoints
│   ├── collector.py          # psutil system & process telemetry collector
│   ├── cluster_manager.py    # Multi-node cluster state & synthetic offsets
│   ├── ml_engine.py          # IsolationForest, XAI attribution, causal DAG, FinOps
│   ├── forecaster.py         # Bayesian Polynomial Ridge Regression forecaster
│   ├── analytics_engine.py   # Bottleneck rules, idle-app detection, safety shield
│   ├── simulator.py          # Fault injection sandbox (CPU/memory/disk/network)
│   ├── test_backend.py       # Backend engine verification script
│   └── requirements.txt      # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.jsx           # Main dashboard layout & polling loop
│   │   └── components/       # ClusterBar, MetricCards, MLInsightsStudio, ForecastingPanel,
│   │                         # FinOpsCard, BottleneckBanner, RecommendationsPanel,
│   │                         # IncidentAuditLog, ProcessTable, SimulatorControls, Header
│   ├── package.json
│   └── vite.config.js
├── screenshots/              # Dashboard & ML view captures
├── PROJECT_REPORT.md         # Detailed technical architecture & report
├── run_live_project.py       # Automated runner for backend + built frontend + capture
├── generate_screenshots.py   # Screenshot generation script
├── selenium_screenshots.py   # Selenium capture utility
└── generate_pdf_report.py    # PDF report generator
```

---

## Getting Started

### 1. Start the Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

### 2. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the Vite dev URL (typically `http://localhost:5173`) in your browser; the frontend connects to the backend at `http://127.0.0.1:8000`.

### 3. Run Backend Check

```bash
cd backend
python test_backend.py
```

---

## Key Backend API Endpoints

- `GET /` — Health/status check
- `GET /api/overview?node_id=...` — Live telemetry, ML insights, causal DAG, forecast, FinOps, and recommendations
- `GET /api/nodes` & `POST /api/nodes/select` — List and switch active cluster nodes
- `GET /api/autopilot` & `POST /api/autopilot` — Inspect or toggle closed-loop remediation
- `GET /api/incidents` — Retrieve self-healing incident audit log
- `POST /api/simulate` & `POST /api/simulate/reset` — Trigger or reset workload stress simulations
- `POST /api/remediate` — Execute targeted process/node remediation
- `POST /api/webhook/test` — Send a test alert webhook
