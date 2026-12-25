import time
from collector import MetricsCollector
from analytics_engine import AnalyticsEngine
from forecaster import ResourceForecaster

print("--- Testing CloudPulse-AI Backend Engine ---")
collector = MetricsCollector()
engine = AnalyticsEngine()
forecaster = ResourceForecaster()

print("1. Collecting baseline telemetry...")
snapshot = collector.collect()
print(f"CPU: {snapshot['cpu']['total_percent']}%, RAM: {snapshot['memory']['percent']}%, Disk: {snapshot['disk']['percent']}%")

print("2. Running Causal Root Cause Analysis...")
analysis = engine.analyze(snapshot)
print(f"Bottleneck: {analysis['bottleneck_type']} | Severity: {analysis['severity']} | Health Score: {analysis['health_score']}")

print("2b. Verifying new telemetry shape (idle tracking + memory-ranked view)...")
assert "top_memory" in snapshot, "snapshot missing 'top_memory'"
assert "top_applications" in snapshot, "snapshot missing 'top_applications'"
assert "browser_tabs" in snapshot, "snapshot missing 'browser_tabs'"
assert isinstance(snapshot["top_memory"], list), "'top_memory' must be a list"
if snapshot["processes"]:
    sample = snapshot["processes"][0]
    for key in ("idle_seconds", "browser_type", "is_self"):
        assert key in sample, f"process dict missing '{key}'"
print(f"top_memory entries: {len(snapshot['top_memory'])} | idle timers tracked: {len(collector.process_idle_since)}")

print("3. Testing Synthetic CPU Spike Simulation...")
collector.set_simulation("cpu_spike", True)
spike_snapshot = collector.collect()
spike_analysis = engine.analyze(spike_snapshot)
print(f"Post-Spike Bottleneck: {spike_analysis['bottleneck_type']} | Primary Score: {spike_analysis['primary_score']}%")

print("4. Testing Forecaster with 6 samples...")
for _ in range(5):
    time.sleep(0.1)
    collector.collect()

forecast_data = forecaster.forecast(list(collector.history))
print(f"Forecast Status: {forecast_data['status']} | Disk TTE Text: {forecast_data['disk_tte_text']}")

print("5. Testing Phase 1 detection logic on deterministic telemetry...")
# Hand-built telemetry: an idle 2.6 GB app + a browser whose heaviest process is
# the GPU helper (not a tab), plus a system process that must never be targeted.
fake_telemetry = {
    "cpu": {"total_percent": 12.0},
    "memory": {"percent": 82.0, "available_mb": 2200.0},
    "disk": {"percent": 40.0, "free_gb": 300.0, "read_speed_mbps": 0.0, "write_speed_mbps": 0.0},
    "network": {"recv_speed_mbps": 0.0, "send_speed_mbps": 0.0},
    "processes": [],
    "top_memory": [
        {"pid": 4242, "name": "Photoshop.exe", "cpu_percent": 0.0, "memory_percent": 22.0,
         "memory_mb": 2600.0, "status": "running", "idle_seconds": 120.0, "browser_type": None, "is_self": False},
        {"pid": 5002, "name": "chrome.exe", "cpu_percent": 0.0, "memory_percent": 12.0,
         "memory_mb": 1500.0, "status": "running", "idle_seconds": 50.0, "browser_type": "gpu", "is_self": False},
        {"pid": 5000, "name": "chrome.exe", "cpu_percent": 1.0, "memory_percent": 10.0,
         "memory_mb": 1200.0, "status": "running", "idle_seconds": 0.0, "browser_type": "main", "is_self": False},
        {"pid": 5001, "name": "chrome.exe", "cpu_percent": 0.0, "memory_percent": 8.0,
         "memory_mb": 900.0, "status": "running", "idle_seconds": 40.0, "browser_type": "renderer", "is_self": False},
        {"pid": 1234, "name": "svchost.exe", "cpu_percent": 0.0, "memory_percent": 12.0,
         "memory_mb": 1500.0, "status": "running", "idle_seconds": 300.0, "browser_type": None, "is_self": False},
    ],
}
recs = {r["id"]: r for r in engine.analyze(fake_telemetry)["recommendations"]}

browser_rec = recs.get("rec_browser_tabs")
assert browser_rec is not None, "browser recommendation not produced"
assert browser_rec["target_pid"] == 5001, (
    f"browser fix must target the renderer (5001), got {browser_rec['target_pid']}")

# Multiple renderer fixture: heaviest tab must rank first, while GPU/main stay excluded.
fake_telemetry["top_memory"].extend([
    {"pid": 5003, "name": "chrome.exe", "cpu_percent": 2.0, "memory_percent": 7.0,
     "memory_mb": 1400.0, "status": "running", "idle_seconds": 15.0,
     "browser_type": "renderer", "is_self": False},
    {"pid": 5004, "name": "chrome.exe", "cpu_percent": 0.2, "memory_percent": 5.0,
     "memory_mb": 500.0, "status": "running", "idle_seconds": 80.0,
     "browser_type": "renderer", "is_self": False},
])
multi_recs = {r["id"]: r for r in engine.analyze(fake_telemetry)["recommendations"]}
multi_browser = multi_recs["rec_browser_tabs"]
assert [t["pid"] for t in multi_browser["tabs"]] == [5003, 5001, 5004],     "browser tabs must be ranked heaviest-to-lightest by RAM"
assert all("cpu_percent" in t and "idle_seconds" in t for t in multi_browser["tabs"])
assert all(t["pid"] not in (5000, 5002) for t in multi_browser["tabs"]),     "GPU/main browser processes must never appear as closeable tabs"

idle_rec = recs.get("rec_idle_app_4242")
assert idle_rec is not None, "idle-app recommendation not produced for Photoshop.exe"
assert idle_rec["target_pid"] == 4242
assert not any("svchost" in r["target_process"].lower() for r in recs.values()), \
    "system process svchost.exe must never be recommended for termination"
grouped = {
    "cpu": {"total_percent": 10.0},
    "memory": {"percent": 75.0, "available_mb": 3000.0},
    "disk": {"percent": 30.0, "free_gb": 500.0, "read_speed_mbps": 0.0, "write_speed_mbps": 0.0},
    "network": {"recv_speed_mbps": 0.0, "send_speed_mbps": 0.0},
    "processes": [],
    "top_memory": [],
    "top_applications": [
        {"pid": 7000, "name": "Code.exe", "memory_mb": 1600.0, "cpu_percent": 0.0,
         "idle_seconds": 60.0, "process_count": 5, "member_pids": [7000,7001,7002,7003,7004],
         "is_self": False, "browser_type": None, "synthetic": False}
    ],
}
group_recs = {r["id"]: r for r in engine.analyze(grouped)["recommendations"]}
code_rec = group_recs.get("rec_idle_app_7000")
assert code_rec is not None, "multi-process app should be recommended as one application"
assert code_rec["action_type"] == "CLOSE_APPLICATION"
assert code_rec["member_pids"] == [7000,7001,7002,7003,7004]

print(f"   -> browser fix targets renderer PID {browser_rec['target_pid']} (not GPU/main); "
      f"idle-app fix targets '{idle_rec['target_process']}'")

print("6. Testing Phase 2 ML Engine (Isolation Forest, XAI, Causal Graph, FinOps)...")
from ml_engine import MLEngine
from cluster_manager import ClusterManager
ml = MLEngine()
cm = ClusterManager()
ml_res = ml.analyze(snapshot, analysis)
assert "ml_anomaly" in ml_res, "missing ml_anomaly"
assert "explainable_ai" in ml_res, "missing explainable_ai"
assert "causal_graph" in ml_res, "missing causal_graph"
assert "finops" in ml_res, "missing finops"
assert len(ml_res["explainable_ai"]["features"]) == 4, "XAI should output 4 feature attributions"
assert len(ml_res["causal_graph"]["nodes"]) == 5, "Causal graph should have 5 system nodes"
print(f"   -> ML Anomaly Score: {ml_res['ml_anomaly']['score']}% | XAI Top Culprit: {ml_res['explainable_ai']['top_culprit']} | Est. Cloud Bill: ${ml_res['finops']['estimated_monthly_bill']}/mo")

print("7. Testing Phase 2 Cluster Manager & Autopilot Orchestration...")
nodes = cm.get_node_list()
assert len(nodes) == 4, "Should manage 4 cluster nodes"
cm.autopilot_enabled = True
cm.log_incident("node-local", "Test Bottleneck", "Auto-remediation applied", "Restored 40% memory", is_autopilot=True)
assert len(cm.incident_history) == 1, "Incident should be logged"
print(f"   -> Managed Cluster Nodes: {[n['name'] for n in nodes]}")
print(f"   -> Autopilot Incident Audit Log: {cm.incident_history[0]['action']}")

print("\nALL BACKEND MODULE TESTS (PHASE 1 & PHASE 2) PASSED PERFECTLY!")

