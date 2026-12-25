"""
CloudPulse-AI: Professional Selenium Screenshot Capture
Takes proper full-section screenshots by scrolling to each part of the live UI.
"""

import os
import sys
import time
import subprocess
import requests
import shutil

sys.stdout.reconfigure(line_buffering=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
FRONTEND_DIST = os.path.join(BASE_DIR, "frontend", "dist")
SS_DIR = os.path.join(BASE_DIR, "screenshots_v2")
os.makedirs(SS_DIR, exist_ok=True)

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
CHROMEDRIVER_PATH = r"C:\Users\arnav\.wdm\drivers\chromedriver\win64\131.0.6778.85\chromedriver-win32\chromedriver.exe"

def wait_for_backend(url, timeout=20):
    for _ in range(timeout):
        try:
            r = requests.get(url, timeout=1.5)
            if r.status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(1)
    return False


def get_driver():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service

    opts = Options()
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1440,900")
    opts.add_argument("--force-device-scale-factor=1")
    # Use real (non-headless) Chrome for full rendering with fonts/colors
    # opts.add_argument("--headless=new")  # commented out to get real visual

    # Try to find chromedriver
    driver_path = None
    possible = [
        CHROMEDRIVER_PATH,
        r"C:\chromedriver.exe",
        r"C:\Windows\chromedriver.exe",
    ]
    for p in possible:
        if os.path.exists(p):
            driver_path = p
            break

    if driver_path:
        print(f"  Using chromedriver: {driver_path}")
        svc = Service(driver_path)
        driver = webdriver.Chrome(service=svc, options=opts)
    else:
        # Let webdriver-manager download the right version
        print("  No chromedriver found locally — using webdriver-manager...")
        from webdriver_manager.chrome import ChromeDriverManager
        svc = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=svc, options=opts)

    return driver


def scroll_and_screenshot(driver, out_path, scroll_y=0, wait_s=1.0, section_height=None):
    """Scroll to position and take a screenshot of the current viewport."""
    driver.execute_script(f"window.scrollTo(0, {scroll_y});")
    time.sleep(wait_s)
    if section_height:
        # Resize window to capture exactly the right section height
        driver.set_window_size(1440, section_height)
        time.sleep(0.3)
    driver.save_screenshot(out_path)
    size = os.path.getsize(out_path)
    print(f"  [OK] {os.path.basename(out_path)} ({size:,} bytes)")


def full_page_screenshot(driver, out_path, wait_s=1.5):
    """Capture the entire page using JS scroll stitching approach via CDP."""
    time.sleep(wait_s)
    # Get full page dimensions
    total_height = driver.execute_script("return document.body.scrollHeight")
    viewport_width = 1440
    # Set window to full height so the whole page is one screenshot
    driver.set_window_size(viewport_width, min(total_height + 80, 12000))
    time.sleep(0.4)
    driver.save_screenshot(out_path)
    size = os.path.getsize(out_path) if os.path.exists(out_path) else 0
    print(f"  [OK FULL] {os.path.basename(out_path)} ({size:,} bytes)")


def get_element_y(driver, selector):
    """Get scroll Y position of a CSS-selected element."""
    try:
        el = driver.find_element("css selector", selector)
        return driver.execute_script("return arguments[0].getBoundingClientRect().top + window.scrollY", el)
    except Exception:
        return 0


def main():
    print("=" * 60)
    print("  CloudPulse-AI Selenium Professional Screenshot Suite")
    print("=" * 60)

    # 1. Start Backend
    print("\n[1/4] Starting FastAPI Backend on port 8000...")
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=BACKEND_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    # 2. Start Frontend
    print("[2/4] Starting Frontend server on port 5173...")
    frontend_proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", "5173", "--directory", FRONTEND_DIST],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    driver = None
    try:
        print("  Waiting for servers...")
        if not wait_for_backend("http://127.0.0.1:8000/"):
            print("  [WARN] Backend didn't respond in time, continuing anyway...")
        if not wait_for_backend("http://127.0.0.1:5173/"):
            print("  [WARN] Frontend didn't respond in time, continuing anyway...")

        print("\n[3/4] Launching Selenium Chrome Driver...")
        driver = get_driver()
        driver.set_window_size(1440, 900)

        # Load the app and wait for React to hydrate and first API poll
        print("  Loading CloudPulse-AI frontend...")
        driver.get("http://127.0.0.1:5173")
        time.sleep(4.0)  # Let React fetch data and render all components

        # -----------------------------------------------------------------------
        # SCREENSHOT 1: Header + Cluster Bar + SimulatorControls (top of page)
        # -----------------------------------------------------------------------
        print("\n[SS-1] Nominal Dashboard — Header, Cluster Nodes, Health...")
        driver.set_window_size(1440, 900)
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1.0)
        scroll_and_screenshot(driver, os.path.join(SS_DIR, "ss01_dashboard_header_cluster.png"),
                               scroll_y=0, wait_s=0.8, section_height=900)

        # -----------------------------------------------------------------------
        # SCREENSHOT 2: Metric Cards (CPU, RAM, Disk, Net) — 4 gauge cards
        # -----------------------------------------------------------------------
        print("[SS-2] Telemetry Metric Cards (CPU, RAM, Disk, Net)...")
        driver.set_window_size(1440, 900)
        # Scroll to MetricCards section
        metric_y = driver.execute_script("""
            var els = document.querySelectorAll('.metric-card, .glass-card');
            for(var i=0;i<els.length;i++){
                var r=els[i].getBoundingClientRect();
                if(r.top>100){return window.scrollY+r.top-80;}
            }
            return 600;
        """)
        driver.execute_script(f"window.scrollTo(0, {max(0, metric_y - 200)});")
        time.sleep(1.0)
        driver.save_screenshot(os.path.join(SS_DIR, "ss02_metric_cards_telemetry.png"))
        print(f"  [OK] ss02_metric_cards_telemetry.png ({os.path.getsize(os.path.join(SS_DIR, 'ss02_metric_cards_telemetry.png')):,} bytes)")

        # -----------------------------------------------------------------------
        # SCREENSHOT 3: ML Insights Studio — full 3-panel (Isolation Forest + XAI + Causal DAG)
        # -----------------------------------------------------------------------
        print("[SS-3] ML Insights Studio — Isolation Forest + XAI + Causal DAG...")
        driver.set_window_size(1440, 950)
        # Find ML section by looking for the section header text
        ml_y = driver.execute_script("""
            var all = document.querySelectorAll('h3, h4');
            for(var i=0;i<all.length;i++){
                if(all[i].textContent.includes('Machine Learning') || all[i].textContent.includes('ML')){
                    return window.scrollY + all[i].getBoundingClientRect().top - 20;
                }
            }
            return 300;
        """)
        driver.execute_script(f"window.scrollTo(0, {max(0, ml_y)});")
        time.sleep(1.0)
        driver.save_screenshot(os.path.join(SS_DIR, "ss03_ml_studio_isolation_xai_causal.png"))
        print(f"  [OK] ss03_ml_studio_isolation_xai_causal.png ({os.path.getsize(os.path.join(SS_DIR, 'ss03_ml_studio_isolation_xai_causal.png')):,} bytes)")

        # -----------------------------------------------------------------------
        # SCREENSHOT 4: Recommendations + Forecasting Panel (2-column row)
        # -----------------------------------------------------------------------
        print("[SS-4] Recommendations + Bayesian Forecasting Panel...")
        driver.set_window_size(1440, 900)
        rec_y = driver.execute_script("""
            var all = document.querySelectorAll('h3, h4');
            for(var i=0;i<all.length;i++){
                if(all[i].textContent.includes('Recommend') || all[i].textContent.includes('Forecast')){
                    return window.scrollY + all[i].getBoundingClientRect().top - 20;
                }
            }
            return 1100;
        """)
        driver.execute_script(f"window.scrollTo(0, {max(0, rec_y)});")
        time.sleep(1.0)
        driver.save_screenshot(os.path.join(SS_DIR, "ss04_recommendations_forecasting.png"))
        print(f"  [OK] ss04_recommendations_forecasting.png ({os.path.getsize(os.path.join(SS_DIR, 'ss04_recommendations_forecasting.png')):,} bytes)")

        # -----------------------------------------------------------------------
        # SCREENSHOT 5: FinOps + Incident Audit Log row
        # -----------------------------------------------------------------------
        print("[SS-5] FinOps Cost Optimization + Incident Audit Log...")
        driver.set_window_size(1440, 900)
        finops_y = driver.execute_script("""
            var all = document.querySelectorAll('h3, h4');
            for(var i=0;i<all.length;i++){
                if(all[i].textContent.includes('FinOps') || all[i].textContent.includes('Cost') || all[i].textContent.includes('Incident')){
                    return window.scrollY + all[i].getBoundingClientRect().top - 20;
                }
            }
            return 1800;
        """)
        driver.execute_script(f"window.scrollTo(0, {max(0, finops_y)});")
        time.sleep(1.0)
        driver.save_screenshot(os.path.join(SS_DIR, "ss05_finops_incident_audit.png"))
        print(f"  [OK] ss05_finops_incident_audit.png ({os.path.getsize(os.path.join(SS_DIR, 'ss05_finops_incident_audit.png')):,} bytes)")

        # -----------------------------------------------------------------------
        # SCREENSHOT 6: Process Table — top applications & idle timers
        # -----------------------------------------------------------------------
        print("[SS-6] Process Table — Top Applications & Idle Timers...")
        driver.set_window_size(1440, 900)
        proc_y = driver.execute_script("""
            var all = document.querySelectorAll('h3, h4, th, table');
            for(var i=0;i<all.length;i++){
                if(all[i].textContent.includes('Process') || all[i].textContent.includes('Application')){
                    return window.scrollY + all[i].getBoundingClientRect().top - 20;
                }
            }
            return 2400;
        """)
        driver.execute_script(f"window.scrollTo(0, {max(0, proc_y)});")
        time.sleep(1.0)
        driver.save_screenshot(os.path.join(SS_DIR, "ss06_process_table.png"))
        print(f"  [OK] ss06_process_table.png ({os.path.getsize(os.path.join(SS_DIR, 'ss06_process_table.png')):,} bytes)")

        # -----------------------------------------------------------------------
        # SCREENSHOT 7: Inject CPU Spike — trigger anomaly via REST API
        # -----------------------------------------------------------------------
        print("\n[4/4] Injecting CPU Spike Anomaly via API...")
        try:
            r = requests.post("http://127.0.0.1:8000/api/simulate",
                              json={"simulation_type": "cpu_spike", "enable": True, "node_id": "node-local"},
                              timeout=3)
            print(f"  -> Simulation: {r.json()}")
        except Exception as e:
            print(f"  -> Error: {e}")

        time.sleep(3.5)  # Let React poll refresh (1.5s interval) and re-render
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(0.8)
        driver.set_window_size(1440, 900)
        driver.save_screenshot(os.path.join(SS_DIR, "ss07_cpu_spike_anomaly_detected.png"))
        print(f"  [OK] ss07_cpu_spike_anomaly_detected.png ({os.path.getsize(os.path.join(SS_DIR, 'ss07_cpu_spike_anomaly_detected.png')):,} bytes)")

        # Also grab ML studio during anomaly
        ml_y2 = driver.execute_script("""
            var all = document.querySelectorAll('h3');
            for(var i=0;i<all.length;i++){
                if(all[i].textContent.includes('Machine Learning') || all[i].textContent.includes('ML')){
                    return window.scrollY + all[i].getBoundingClientRect().top - 20;
                }
            }
            return 300;
        """)
        driver.execute_script(f"window.scrollTo(0, {max(0, ml_y2)});")
        time.sleep(0.8)
        driver.save_screenshot(os.path.join(SS_DIR, "ss08_ml_anomaly_regime.png"))
        print(f"  [OK] ss08_ml_anomaly_regime.png ({os.path.getsize(os.path.join(SS_DIR, 'ss08_ml_anomaly_regime.png')):,} bytes)")

        # -----------------------------------------------------------------------
        # SCREENSHOT 8: Enable Autopilot & capture self-healing
        # -----------------------------------------------------------------------
        print("[SS-9] Activating Autopilot Self-Healing...")
        try:
            r = requests.post("http://127.0.0.1:8000/api/autopilot",
                              json={"enabled": True}, timeout=3)
            print(f"  -> Autopilot: {r.json()}")
        except Exception as e:
            print(f"  -> Error: {e}")

        time.sleep(5.0)  # Wait for autopilot 3s hysteresis + heal event
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1.0)
        driver.set_window_size(1440, 900)
        driver.save_screenshot(os.path.join(SS_DIR, "ss09_autopilot_self_healed.png"))
        print(f"  [OK] ss09_autopilot_self_healed.png ({os.path.getsize(os.path.join(SS_DIR, 'ss09_autopilot_self_healed.png')):,} bytes)")

        # Capture the incident audit log after healing
        audit_y = driver.execute_script("""
            var all = document.querySelectorAll('h3, h4');
            for(var i=0;i<all.length;i++){
                if(all[i].textContent.includes('Incident') || all[i].textContent.includes('Audit')){
                    return window.scrollY + all[i].getBoundingClientRect().top - 20;
                }
            }
            return 1800;
        """)
        driver.execute_script(f"window.scrollTo(0, {max(0, audit_y)});")
        time.sleep(0.8)
        driver.save_screenshot(os.path.join(SS_DIR, "ss10_autopilot_audit_trail.png"))
        print(f"  [OK] ss10_autopilot_audit_trail.png ({os.path.getsize(os.path.join(SS_DIR, 'ss10_autopilot_audit_trail.png')):,} bytes)")

        # Reset simulation
        try:
            requests.post("http://127.0.0.1:8000/api/simulate/reset", timeout=2)
        except Exception:
            pass

        print("\n[SUCCESS] All Selenium screenshots captured professionally!")

        # Copy to Desktop folder
        desktop_ss = r"C:\Users\arnav\OneDrive\Desktop\CloudPulse_Screenshots"
        os.makedirs(desktop_ss, exist_ok=True)
        for f in os.listdir(SS_DIR):
            if f.endswith(".png"):
                shutil.copy2(os.path.join(SS_DIR, f), os.path.join(desktop_ss, f))
        print(f"[COPY] Screenshots copied to {desktop_ss}")

    finally:
        if driver:
            try:
                driver.quit()
            except Exception:
                pass
        print("\nShutting down servers...")
        try:
            backend_proc.terminate()
        except Exception:
            pass
        try:
            frontend_proc.terminate()
        except Exception:
            pass
        print("Done.")


if __name__ == "__main__":
    main()

