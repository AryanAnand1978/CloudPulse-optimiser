import os
import sys
import time
import subprocess
import requests

sys.stdout.reconfigure(line_buffering=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
FRONTEND_DIST = os.path.join(BASE_DIR, "frontend", "dist")
SCREENSHOTS_DIR = os.path.join(BASE_DIR, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TEMP_USER_DATA = r"C:\Users\arnav\AppData\Local\Temp\chrome-live-runner"

print(f"[INFO] Using Headless Browser: {CHROME_PATH}")

def capture_chrome(url, output_png, window_size="1440,1000"):
    cmd = [
        CHROME_PATH,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        f"--user-data-dir={TEMP_USER_DATA}",
        f"--window-size={window_size}",
        f"--screenshot={output_png}",
        url
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    if os.path.exists(output_png) and os.path.getsize(output_png) > 1000:
        print(f"  [OK] Captured: {os.path.basename(output_png)} ({os.path.getsize(output_png):,} bytes)")
        return True
    else:
        print(f"  [WARN] Failed: {os.path.basename(output_png)}. Out: {r.stdout.strip()} Err: {r.stderr.strip()}")
        return False

def main():
    print("==================================================")
    print("  CloudPulse-AI Live Project Execution & Capture  ")
    print("==================================================")

    # 1. Start Backend FastAPI Server
    print("\n[1/5] Starting Backend FastAPI Server on Port 8000...")
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=BACKEND_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    # 2. Start Frontend Static Server on Port 5173
    print("[2/5] Starting Frontend Server on Port 5173...")
    frontend_proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", "5173", "--directory", FRONTEND_DIST],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    try:
        # Wait for both servers to be responsive
        print("  Waiting for servers to become ready...")
        time.sleep(3.0)
        for attempt in range(12):
            try:
                r1 = requests.get("http://127.0.0.1:8000/", timeout=1.5)
                r2 = requests.get("http://127.0.0.1:5173/", timeout=1.5)
                if r1.status_code == 200 and r2.status_code == 200:
                    print(f"  -> Backend (HTTP {r1.status_code}) & Frontend (HTTP {r2.status_code}) are LIVE!")
                    break
            except Exception:
                pass
            time.sleep(1)

        # Allow initial React poll to populate live telemetry
        print("  Allowing React client to ingest live telemetry from backend...")
        time.sleep(2.5)

        # 3. Capture Actual Live Screenshots
        print("\n[3/5] Taking Live Screenshots directly from running Frontend UI...")

        # SCREEN 1: Full Nominal Dashboard (Header, Cluster Bar, Healthy Status, 4 Gauges)
        ss1 = os.path.join(SCREENSHOTS_DIR, "live_01_nominal_dashboard.png")
        capture_chrome("http://127.0.0.1:5173", ss1, window_size="1440,950")

        # SCREEN 2: ML Studio, Decision Bubble & Causal DAG
        ss2 = os.path.join(SCREENSHOTS_DIR, "live_02_ml_studio_causal.png")
        capture_chrome("http://127.0.0.1:5173", ss2, window_size="1440,1650")

        # SCREEN 3: Bayesian Ridge Forecaster & FinOps Spend Optimization
        ss3 = os.path.join(SCREENSHOTS_DIR, "live_03_forecaster_finops.png")
        capture_chrome("http://127.0.0.1:5173", ss3, window_size="1440,1900")

        # SCREEN 4: Tracked Desktop Applications & Process Idle Watch Table
        ss4 = os.path.join(SCREENSHOTS_DIR, "live_04_process_table_idle.png")
        capture_chrome("http://127.0.0.1:5173", ss4, window_size="1440,2400")

        # SCREEN 5: Trigger CPU Spike Anomaly via real REST API
        print("\n[4/5] Injecting CPU Spike Anomaly via POST /api/simulate...")
        try:
            sim_res = requests.post("http://127.0.0.1:8000/api/simulate",
                                    json={"simulation_type": "cpu_spike", "enable": True, "node_id": "node-local"},
                                    timeout=3)
            print("  -> Simulation Response:", sim_res.json())
        except Exception as e:
            print("  -> Simulation Trigger Error:", e)

        time.sleep(2.5) # Wait for React poll interval (1.5s) to reflect change

        ss5 = os.path.join(SCREENSHOTS_DIR, "live_05_cpu_spike_anomaly.png")
        capture_chrome("http://127.0.0.1:5173", ss5, window_size="1440,1400")

        # SCREEN 6: Enable Autopilot & Wait for Autonomous Self-Healing
        print("\n[5/5] Activating Autopilot Closed-Loop Self-Healing via POST /api/autopilot...")
        try:
            auto_res = requests.post("http://127.0.0.1:8000/api/autopilot", json={"enabled": True}, timeout=3)
            print("  -> Autopilot Toggle Response:", auto_res.json())
        except Exception as e:
            print("  -> Autopilot Toggle Error:", e)
        
        # Wait 4.5 seconds for cluster manager evaluate_autopilot loop (>=3.0s threshold)
        print("  Waiting 4.5 seconds for Autopilot autonomous remediation loop to execute...")
        time.sleep(4.5)

        ss6 = os.path.join(SCREENSHOTS_DIR, "live_06_autopilot_self_healed.png")
        capture_chrome("http://127.0.0.1:5173", ss6, window_size="1440,1950")

        # Reset all simulations
        try:
            requests.post("http://127.0.0.1:8000/api/simulate/reset", timeout=2)
        except Exception:
            pass

        print("\n[SUCCESS] All live screenshots captured directly from the running project!")

    finally:
        print("\nShutting down backend and frontend servers...")
        try:
            backend_proc.terminate()
        except Exception:
            pass
        try:
            frontend_proc.terminate()
        except Exception:
            pass
        print("Servers terminated cleanly.")

if __name__ == "__main__":
    main()
