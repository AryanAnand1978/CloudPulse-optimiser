# CloudPulse-AI (Phase 2): Autonomous Cloud Performance Optimizer & Causal AI Intelligence Engine

---

## 📋 Executive Project Summary

| Parameter | Specification |
| :--- | :--- |
| **Project Name** | **CloudPulse-AI Phase 2 Intelligence Engine** |
| **Domain** | Cloud Infrastructure, Autonomous Systems, Site Reliability Engineering (SRE), Machine Learning, FinOps |
| **System Architecture** | Decoupled Client-Server Microservices (FastAPI REST Backend + React 19 / Vite Glassmorphic Frontend) |
| **Core AI/ML Algorithms** | Multivariate Isolation Forest, Dynamic Moving-Window Z-Score Learning, Bayesian Polynomial Ridge Regression ($degree=2$), Exponential Moving Average (EMA) Score Smoothing, Causal Directed Acyclic Graph (DAG) Cascades |
| **Autonomous Control** | Closed-Loop Self-Healing Autopilot Engine with Tamper-Proof Audit Logging & Outgoing Webhook Alerting |
| **Safety Mechanisms** | NT Kernel & POSIX Critical Process Shield, Dwell-Time Persistence Hysteresis ($7.0\text{s}$), Browser Renderer/Helper Role Disambiguation |
| **Generated Artifacts** | **`PROJECT_REPORT.pdf`** (6-page complete PDF report with embedded live screenshots), 6 Real Browser Live Screenshots |

---

## 🏛️ System Architecture & Workflow Pipeline

The CloudPulse-AI Phase 2 engine operates on an end-to-end telemetry ingestion, multivariate statistical learning, causal inference, probabilistic time-to-exhaustion (TTE) forecasting, and autonomous closed-loop self-healing pipeline.

```mermaid
flowchart TD
    subgraph MultiNodeCluster["Cluster Telemetry Layer"]
        NL["Node-Local (Bare Metal Laptop)"]
        NW["Node-Web-01 (AWS t3.large Nginx)"]
        ND["Node-DB-Primary (AWS c5.2xlarge Postgres)"]
        NK["Node-Worker-01 (AWS t3.medium Async Pool)"]
        COL["MetricsCollector (psutil, process_iter, cmdline)"]
        NL --> COL
        NW --> COL
        ND --> COL
        NK --> COL
    end

    subgraph IntelligenceEngine["Phase 2 Backend Intelligence Engine"]
        ML["MLEngine: Multivariate Isolation Forest (n=45, contam=0.04)"]
        EMA["EMA Smoothing (alpha=0.22) & Dwell Filter (7.0s)"]
        DEC["2D Decision Space (Safe Operating Ellipse)"]
        XAI["Explainable AI (SHAP-Style Feature Attribution)"]
        DAG["Causal Dependency Graph (RCA Failure Cascade)"]
        RIDGE["Bayesian Polynomial Ridge Forecaster (scikit-learn)"]
        FIN["FinOps Cloud Spend & Right-Sizing Engine"]
        RCA["AnalyticsEngine: Root Cause Disambiguation"]
        AUTO["ClusterManager: Autopilot Closed-Loop Self-Healing"]

        COL --> ML
        COL --> RCA
        COL --> RIDGE
        ML --> EMA
        EMA --> DEC
        ML --> XAI
        ML --> DAG
        ML --> FIN
        RCA --> AUTO
    end

    subgraph FrontendDashboard["React 19 Glassmorphic Dashboard"]
        HDR["Header & Health Badge"]
        CBAR["Cluster Node Bar & Autopilot Switch"]
        BNR["Bottleneck Status Banner"]
        MC["Real-Time 4-Metric Glass Cards"]
        MLST["ML Studio: Decision Bubble, XAI, Causal DAG"]
        FORE["Forecasting Panel: 95% Bayesian Fan Chart"]
        FINC["FinOps Card: Spend & Right-Sizing ROI"]
        AUD["Incident & Autopilot Audit Log"]
        PTAB["Tracked Desktop Applications & Process Table"]
        SIM["Workload Stress Sandbox (Research Injection Suite)"]
    end

    IntelligenceEngine --> FrontendDashboard
    AUTO -->|Closed-Loop Remediation| COL
    FrontendDashboard -->|User One-Click Fixes| AUTO
```

---

## 🔬 Module-by-Module Technical Breakdown with Live Browser Screenshots

---

### MODULE 1: Real-Time Host & Multi-Node Cluster Telemetry Engine
- **Source Files**: `backend/collector.py`, `backend/cluster_manager.py`, `frontend/src/components/ClusterBar.jsx`, `frontend/src/components/MetricCards.jsx`
- **Core Functionality**:
  1. High-frequency non-blocking OS sampling via `psutil` across CPU, Virtual Memory, Physical Storage I/O, and Network Interfaces.
  2. Multi-Node Cluster abstraction supporting dynamic node switching across:
     - `node-local`: Bare Metal Host Workstation.
     - `node-web-01`: Web Ingress Tier (Nginx, AWS t3.large).
     - `node-db-primary`: Primary Database Cluster (PostgreSQL, AWS c5.2xlarge).
     - `node-worker-01`: Async Worker Pool (AWS t3.medium).
  3. Process hierarchy inspection via `psutil.process_iter`, tracking Parent Process ID (`ppid`), Root Application grouping, and process idle time.
  4. Granular browser tab disambiguation via CLI role token classification: identifies `renderer` processes (killable tabs) versus `gpu`, `utility`, `crashpad`, and `main` browser windows.

#### 📸 Actual Live Screenshot 1: Real-Time Running Dashboard (Nominal Operating State)
![Module 1: Real-Time Cluster Telemetry](./screenshots/live_01_nominal_dashboard.png)

---

### MODULE 2: Multivariate Anomaly Detection & 2D Decision Space
- **Source Files**: `backend/ml_engine.py`, `frontend/src/components/MLInsightsStudio.jsx`
- **Core Functionality**:
  1. Replaces brittle hardcoded scalar thresholds with an online Multivariate Isolation Forest (`n_estimators=45`, `contamination=0.04`).
  2. Input feature vector: $\mathbf{x} = [\text{CPU}\%, \text{RAM}\%, \text{Disk IO (MB/s)}, \text{Network (MB/s)}]$.
  3. Pre-seeded with 80 baseline nominal vectors to ensure instant cold-start calibration.
  4. Moving historical baseline statistical tracking ($60$-sample moving window) computing feature Z-scores $(\mu, \sigma)$.
  5. Exponential Moving Average (EMA) filtering ($\alpha=0.22$) preventing spurious single-second jitter.
  6. Persistence Dwell Filter: Anomalies must persist for $\ge 7.0\text{s}$ before triggering critical alarms.
  7. Computes a dynamic 2D Decision Space $(CPU \times RAM)$ with an adaptive operating ellipse and live coordinate tracking.

#### 📸 Actual Live Screenshot 2: ML Studio, Decision Bubble & Causal DAG
![Module 2: Isolation Forest Decision Space](./screenshots/live_02_ml_studio_causal.png)

---

### MODULE 3: Explainable AI (XAI) Attribution & Causal Dependency Graph
- **Source Files**: `backend/ml_engine.py`, `backend/analytics_engine.py`, `frontend/src/components/MLInsightsStudio.jsx`
- **Core Functionality**:
  1. SHAP-inspired Explainable AI (XAI) attribution ranking decomposing system stress into exact proportional weights across all 4 subsystems.
  2. Eliminates "black box" ML by explaining *why* an anomaly occurred.
  3. Interactive Directed Acyclic Graph (DAG) modeling root-cause failure cascades through 5 system nodes:
     - Storage Subsystem $\to$ CPU Execution Engine (via I/O Wait States)
     - Network Gateway $\to$ CPU Execution Engine (via Packet SoftIRQs)
     - Memory Manager $\to$ Application Service Mesh (via OOM Thrashing)
     - CPU Execution Engine $\to$ Application Service Mesh (via Thread Starvation)
  4. Disambiguates symptoms from root causes (e.g., high CPU caused by storage iowait thrashing is flagged as `STORAGE-BOUND` root cause, not `CPU-BOUND`).

#### 📸 Detailed XAI Attribution & Causal Topology Graph
![Module 3: Explainable AI & Causal DAG](./screenshots/screenshot_03_causal_dag_and_xai.png)

---

### MODULE 4: Probabilistic Bayesian Resource Saturation & TTE Forecaster
- **Source Files**: `backend/forecaster.py`, `frontend/src/components/ForecastingPanel.jsx`
- **Core Functionality**:
  1. Utilizes Scikit-Learn's `BayesianRidge` regression with second-order polynomial feature expansion ($\text{degree}=2$).
  2. Accurately fits non-linear trajectories, detecting acceleration curvature (e.g. quadratic memory leaks where consumption accelerates).
  3. Computes mathematically rigorous 95% Bayesian Credible Fan Bounds based on posterior standard deviations.
  4. Predicts exact Time-To-Exhaustion (TTE) for both Memory (OOM threshold at $98\%$) and Storage ($100\%$ exhaustion).
  5. Projects a 60-minute future timeline with dynamic confidence fan bounds ($t+0\text{m}, +10\text{m}, +20\text{m}, +30\text{m}, +40\text{m}, +50\text{m}, +60\text{m}$).

#### 📸 Actual Live Screenshot 3: Bayesian Ridge Forecaster & FinOps Card
![Module 4: Bayesian Ridge Forecaster](./screenshots/live_03_forecaster_finops.png)

---

### MODULE 5: FinOps Cloud Cost & Right-Sizing Intelligence
- **Source Files**: `backend/ml_engine.py`, `frontend/src/components/FinOpsCard.jsx`
- **Core Functionality**:
  1. Real-time translation of compute and memory utilization metrics into dollar cloud infrastructure spend.
  2. Continuous computation of unallocated capacity waste.
  3. Dynamic instance tier mapping (AWS EC2 baseline: `t3.xlarge`, `t3.medium`, `c5.2xlarge`).
  4. Prescriptive downsizing and upsizing recommendations with projected monthly ROI savings.

#### 📸 Detailed FinOps Cloud Cost Optimization Card
![Module 5: FinOps Cloud Cost Optimization](./screenshots/screenshot_05_finops_cloud_cost.png)

---

### MODULE 6: Causal Root Cause Analysis & Desktop Process Table
- **Source Files**: `backend/analytics_engine.py`, `frontend/src/components/ProcessTable.jsx`
- **Core Functionality**:
  1. Causal Disambiguation Algorithm identifies primary system bottleneck.
  2. Safety Shields: Hardcoded protected list and vendor prefix filters preventing termination of core OS kernel (`ntoskrnl`, `services.exe`, `explorer.exe`), antivirus (`MsMpEng`), or OEM hardware drivers (`Intel`, `Realtek`, `Dell`, `Nvidia`).
  3. Desktop Application Idle Watch: Aggregates Electron/VS Code sub-processes; detects idle applications holding $>250\text{ MB}$ RAM for $>15\text{s}$.
  4. Browser Tab Isolation: Groups browser renderers; ranks tabs by memory consumption; enables one-click closing of offending tabs without crashing the browser main window.

#### 📸 Actual Live Screenshot 4: Tracked Desktop Applications & Process Idle Watch
![Module 6: Desktop Applications & Process Idle Watch](./screenshots/live_04_process_table_idle.png)

---

### MODULE 7: Cloud Workload Stress Sandbox Under Active Anomaly
- **Source Files**: `backend/simulator.py`, `frontend/src/components/SimulatorControls.jsx`
- **Core Functionality**:
  1. Research harness allowing engineers to inject synthetic failure modes in real time: CPU Thread Spikes, Memory Leaks, Storage Bloat, Network Ingress Floods.
  2. Live detection: When injected, the Primary Bottleneck banner shifts to `CRITICAL` Amber/Red, the impact score reaches $74.8\%$, and the offending PID is isolated immediately.

#### 📸 Actual Live Screenshot 5: Active CPU Spike Simulation Anomaly
![Module 7: Active CPU Spike Anomaly](./screenshots/live_05_cpu_spike_anomaly.png)

---

### MODULE 8: Autonomous Self-Healing (Autopilot) & Incident Audit Log
- **Source Files**: `backend/cluster_manager.py`, `backend/app.py`, `frontend/src/components/IncidentAuditLog.jsx`
- **Core Functionality**:
  1. Closed-loop autonomous healing without human-in-the-loop: when a sustained anomaly or bottleneck condition persists for $\ge 3.0\text{s}$, the Autopilot engine automatically executes remediation.
  2. Autonomous actions: Runaway CPU throttling, container memory recycling, temporary cache purging, network rate limiting.
  3. Tamper-Proof Incident Audit Log tracking timestamp, node ID, issue description, action executed, and resulting impact.

#### 📸 Actual Live Screenshot 6: Autopilot Autonomous Self-Healing & Incident Audit Trail
![Module 8: Autopilot Autonomous Healing](./screenshots/live_06_autopilot_self_healed.png)

---

## 🧪 Comprehensive Verification & Test Suite Output

```text
--- Testing CloudPulse-AI Backend Engine ---
1. Collecting baseline telemetry... CPU: 17.1%, RAM: 54.8%, Disk: 86.4%
2. Running Causal Root Cause Analysis... Bottleneck: OPTIMAL | Severity: NORMAL | Health Score: 100.0
2b. Verifying new telemetry shape (idle tracking + memory-ranked view)... top_memory entries: 2 | idle timers: 2
3. Testing Synthetic CPU Spike Simulation... Post-Spike Bottleneck: CPU-BOUND | Score: 77.5%
4. Testing Forecaster with 6 samples... Forecast Status: ACTIVE | Disk TTE: Stable
5. Testing Phase 1 detection logic... browser fix targets renderer PID 5001; idle-app targets Photoshop.exe
6. Testing Phase 2 ML Engine... Score: 11.2% | Top Culprit: Memory Footprint | Spend: $121.5/mo
7. Testing Phase 2 Cluster Manager & Autopilot... 4 Nodes Managed | Auto-remediation logged

ALL BACKEND MODULE TESTS (PHASE 1 & PHASE 2) PASSED PERFECTLY!
```

---

## 🚀 How to Run the Full Stack Live

### Step 1: Start Backend Server
```powershell
cd c:\Users\arnav\OneDrive\Desktop\finall\cloud-performance-optimizer\backend
python -m uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```
*API Swagger Docs available at:* `http://127.0.0.1:8000/docs`

### Step 2: Start Frontend Application
```powershell
cd c:\Users\arnav\OneDrive\Desktop\finall\cloud-performance-optimizer\frontend
npm run dev
```
*Frontend UI opens at:* `http://localhost:5173`
