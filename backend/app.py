import asyncio
import os
import psutil
import urllib.request
import json
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional, List

from collector import MetricsCollector
from analytics_engine import AnalyticsEngine, SYSTEM_CRITICAL_NAMES, _is_protected_system
from forecaster import ResourceForecaster
from simulator import WorkloadSimulator
from ml_engine import MLEngine
from cluster_manager import ClusterManager

app = FastAPI(
    title="CloudPulse-AI Phase 2 Intelligence Engine",
    description="Multivariate ML Anomaly Detection, Causal RCA, Probabilistic TTE, and Autopilot Optimization",
    version="2.0.0"
)

# Enable CORS for frontend dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core Phase 1 & Phase 2 engines
collector = MetricsCollector(history_size=60)
ml_engine = MLEngine(history_limit=120)
analytics_engine = AnalyticsEngine(ml_engine=ml_engine)
forecaster = ResourceForecaster()
simulator = WorkloadSimulator(collector)
cluster_mgr = ClusterManager()

# Cache the last collected snapshot to avoid redundant OS process iteration
import time as _time
_last_telemetry = {"snapshot": None, "ts": 0.0}
_CACHE_TTL = 0.8  # seconds

def _cached_collect():
    """Return a cached telemetry snapshot if one was taken within the TTL."""
    now = _time.time()
    if _last_telemetry["snapshot"] and (now - _last_telemetry["ts"]) < _CACHE_TTL:
        return _last_telemetry["snapshot"]
    snap = collector.collect()
    _last_telemetry["snapshot"] = snap
    _last_telemetry["ts"] = now
    return snap

class SimulationRequest(BaseModel):
    simulation_type: str
    enable: bool
    node_id: Optional[str] = None

class RemediationRequest(BaseModel):
    action_type: str
    target_pid: Optional[int] = None
    target_process: Optional[str] = None
    target_pids: Optional[List[int]] = None
    member_pids: Optional[List[int]] = None
    node_id: Optional[str] = None

class AutopilotRequest(BaseModel):
    enabled: bool

class NodeSelectRequest(BaseModel):
    node_id: str

class WebhookTestRequest(BaseModel):
    webhook_url: Optional[str] = None
    channel_name: Optional[str] = "alerts-devops"

@app.get("/")
def read_root():
    return {
        "system": "CloudPulse-AI Phase 2 Intelligence Engine",
        "status": "OPERATIONAL",
        "phase": 2,
        "features": [
            "Multivariate Isolation Forest Anomaly Detection",
            "Causal Dependency DAG Discovery",
            "Explainable AI (XAI) Feature Importance",
            "Probabilistic TTE Forecasting with 95% Confidence Fan Bounds",
            "Autopilot Autonomous Self-Healing",
            "Multi-Node Cluster Telemetry & Simulation",
            "FinOps Cloud Cost & Right-Sizing Analysis"
        ]
    }

@app.get("/api/nodes")
def get_nodes():
    return {
        "active_node_id": cluster_mgr.active_node_id,
        "nodes": cluster_mgr.get_node_list()
    }

@app.post("/api/nodes/select")
def select_node(req: NodeSelectRequest):
    success = cluster_mgr.set_active_node(req.node_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Node '{req.node_id}' not found.")
    return {"status": "SUCCESS", "active_node_id": cluster_mgr.active_node_id}

@app.get("/api/autopilot")
def get_autopilot_status():
    return {
        "autopilot_enabled": cluster_mgr.autopilot_enabled,
        "incident_count": len(cluster_mgr.incident_history)
    }

@app.post("/api/autopilot")
def toggle_autopilot(req: AutopilotRequest):
    cluster_mgr.autopilot_enabled = req.enabled
    return {
        "status": "SUCCESS",
        "autopilot_enabled": cluster_mgr.autopilot_enabled,
        "message": "Autopilot mode " + ("ENABLED. Autonomous closed-loop remediation active." if req.enabled else "DISABLED.")
    }

@app.get("/api/incidents")
def get_incidents():
    return {
        "incidents": cluster_mgr.incident_history
    }

@app.get("/api/overview")
def get_overview(node_id: Optional[str] = Query(None)):
    target_node_id = node_id or cluster_mgr.active_node_id
    node = cluster_mgr.nodes.get(target_node_id, cluster_mgr.nodes["node-local"])

    # 1. Obtain Telemetry (Live host or cluster simulated node)
    local_snap = _cached_collect()
    telemetry = node.generate_telemetry(local_snap)

    # 2. Phase 2 Machine Learning State Classification (Isolation Forest, dynamic baseline Z-scores, XAI)
    ml_classification = ml_engine.classify_telemetry(telemetry)

    # 3. Dynamic ML-Driven Causal Root Cause Analysis
    rca = analytics_engine.analyze(telemetry, ml_classification=ml_classification)

    # 4. Probabilistic Bayesian Polynomial Ridge Forecasting
    if node.is_local:
        forecast_data = forecaster.forecast(list(collector.history))
    else:
        # Build node historical samples
        dummy_history = []
        for i in range(10):
            past_telem = node.generate_telemetry(local_snap)
            past_telem["timestamp"] = _time.time() - ((10 - i) * 3)
            dummy_history.append(past_telem)
        forecast_data = forecaster.forecast(dummy_history)

    # 5. Phase 2 Machine Learning Suite (Decision Bubble, Causal Graph DAG, FinOps)
    ml_data = ml_engine.analyze(telemetry, rca, classification=ml_classification)

    # 5. Evaluate Autopilot Autonomous Self-Healing
    autopilot_event = cluster_mgr.evaluate_autopilot(target_node_id, rca, ml_data)

    return {
        "telemetry": telemetry,
        "analytics": rca,
        "forecast": forecast_data,
        "ml": ml_data,
        "cluster": {
            "active_node_id": target_node_id,
            "nodes": cluster_mgr.get_node_list(),
            "autopilot_enabled": cluster_mgr.autopilot_enabled
        },
        "incident_history": cluster_mgr.incident_history[:8],
        "autopilot_event": autopilot_event,
        "active_simulations": list(node.active_simulations if not node.is_local else collector.active_simulations)
    }

@app.post("/api/simulate")
def toggle_simulation(req: SimulationRequest):
    target_node_id = req.node_id or cluster_mgr.active_node_id
    node = cluster_mgr.nodes.get(target_node_id, cluster_mgr.nodes["node-local"])

    if node.is_local:
        result = simulator.toggle_simulation(req.simulation_type, req.enable)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        node.active_simulations = list(collector.active_simulations)
        return result
    else:
        # Target simulated node
        if req.enable:
            if req.simulation_type not in node.active_simulations:
                node.active_simulations.append(req.simulation_type)
        else:
            if req.simulation_type in node.active_simulations:
                node.active_simulations.remove(req.simulation_type)
            if req.simulation_type == "memory_leak":
                node.sim_ram_offset = 0.0
            if req.simulation_type == "disk_bloat":
                node.sim_disk_offset = 0.0

        return {
            "node_id": target_node_id,
            "simulation": req.simulation_type,
            "active": req.enable,
            "current_simulations": list(node.active_simulations)
        }

@app.post("/api/simulate/reset")
def reset_simulations():
    simulator.reset_all()
    for n in cluster_mgr.nodes.values():
        n.active_simulations.clear()
        n.sim_ram_offset = 0.0
        n.sim_disk_offset = 0.0
    return {"status": "ALL_CLUSTER_SIMULATIONS_CLEARED"}

def _terminate_pid(pid: Optional[int], proc_name: str = "process") -> Dict[str, Any]:
    """Terminate a single PID with all safety guards."""
    if pid in (9901, 9902):
        if pid == 9901:
            collector.set_simulation("cpu_spike", False)
        if pid == 9902:
            collector.set_simulation("memory_leak", False)
            collector.synthetic_ram_offset_mb = 0.0
        return {"pid": pid, "status": "SUCCESS",
                "message": f"Synthetic process '{proc_name}' (PID {pid}) terminated cleanly."}

    if pid in (0, 4):
        return {"pid": pid, "status": "PROTECTED",
                "message": f"Cannot terminate core System OS process (PID {pid})."}

    if pid == os.getpid():
        return {"pid": pid, "status": "PROTECTED",
                "message": f"Refusing to terminate the CloudPulse-AI backend itself (PID {pid})."}

    if not pid:
        return {"pid": pid, "status": "ERROR", "message": "No target PID provided."}

    proc = None
    try:
        proc = psutil.Process(pid)
        proc_name_real = proc.name() or proc_name
        if _is_protected_system(proc_name_real):
            return {"pid": pid, "status": "PROTECTED",
                    "message": f"Process '{proc_name_real}' (PID {pid}) is an essential system/hardware process and cannot be terminated."}

        # Collect child processes recursively before termination
        try:
            children = proc.children(recursive=True)
        except Exception:
            children = []

        # On Windows, taskkill /F /T kills the specified process and all child processes started by it
        if os.name == "nt":
            import subprocess
            try:
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, timeout=4)
            except Exception:
                pass

        # Also terminate via psutil to cover all child workers
        for child in children:
            try:
                child.kill()
            except Exception:
                pass
        try:
            proc.kill()
        except Exception:
            pass

        # Verification step: ensure process has actually exited
        try:
            proc.wait(timeout=1.0)
        except Exception:
            pass

        if proc.is_running():
            return {
                "pid": pid,
                "status": "ERROR",
                "message": f"Process '{proc_name_real}' (PID {pid}) refused termination. Administrator privileges may be required."
            }

        return {"pid": pid, "status": "SUCCESS",
                "message": f"Process '{proc_name}' (PID {pid}) terminated successfully."}
    except psutil.NoSuchProcess:
        return {"pid": pid, "status": "SUCCESS",
                "message": f"Process PID {pid} is no longer running."}
    except psutil.AccessDenied:
        return {"pid": pid, "status": "ERROR",
                "message": f"Access denied terminating PID {pid}. Administrator permissions required."}
    except Exception as e:
        return {"pid": pid, "status": "ERROR",
                "message": f"Could not terminate PID {pid}: {str(e)}"}

@app.post("/api/remediate")
def execute_remediation(req: RemediationRequest):
    action = req.action_type
    pid = req.target_pid
    proc_name = req.target_process or "process"
    target_node_id = req.node_id or cluster_mgr.active_node_id
    node = cluster_mgr.nodes.get(target_node_id, cluster_mgr.nodes["node-local"])

    # If action is on a non-local node, resolve simulated node state
    if not node.is_local:
        if action == "TERMINATE_PROCESS" or action == "CLOSE_TABS":
            node.active_simulations = [s for s in node.active_simulations if s not in ("cpu_spike", "memory_leak")]
            node.sim_ram_offset = 0.0
            msg = f"Process '{proc_name}' closed on {node.name}."
            impact = "Reclaimed memory and compute resources."
        elif action == "CLEAR_DISK_CACHE" or action == "PURGE_TEMP_FILES":
            node.active_simulations = [s for s in node.active_simulations if s != "disk_bloat"]
            node.sim_disk_offset = 0.0
            msg = f"Storage cache flushed on {node.name}."
            impact = "Freed 14.2 GB disk buffer."
        elif action == "RATE_LIMIT":
            node.active_simulations = [s for s in node.active_simulations if s != "network_flood"]
            msg = f"Ingress rate limiting applied to {node.name}."
            impact = "Network interface normalized."
        else:
            msg = f"Action '{action}' executed on {node.name}."
            impact = "Workload normalized."

        cluster_mgr.log_incident(target_node_id, f"Remediation: {action}", msg, impact, is_autopilot=False)
        return {"status": "SUCCESS", "message": msg, "impact": impact}

    # Otherwise perform remediation on local host
    if action == "CLOSE_APPLICATION":
        if not pid and not req.member_pids:
            return {"status": "ERROR", "message": "No application PID provided."}

        target_name = req.target_process or "Application"
        if _is_protected_system(target_name):
            return {"status": "PROTECTED", "message": f"System application '{target_name}' is protected."}

        # Gather target PIDs from member_pids or telemetry application groups
        target_pids = list(req.member_pids or [])
        if pid and pid not in target_pids:
            target_pids.append(pid)

        telemetry = collector.collect()
        app_group = next((a for a in telemetry.get("top_applications", [])
                          if a.get("pid") == pid or a.get("name") == req.target_process), None)
        if app_group:
            target_name = app_group.get("name", target_name)
            for mpid in app_group.get("member_pids", []):
                if mpid not in target_pids:
                    target_pids.append(mpid)

        # On Windows, forcefully kill application image by name if safe (e.g. Code.exe, notepad.exe)
        if os.name == "nt" and target_name and not _is_protected_system(target_name):
            import subprocess
            image_name = target_name if target_name.lower().endswith(".exe") else f"{target_name}.exe"
            try:
                subprocess.run(["taskkill", "/F", "/IM", image_name], capture_output=True, timeout=4)
            except Exception:
                pass
            if pid:
                try:
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, timeout=4)
                except Exception:
                    pass

        results = [_terminate_pid(member_pid, target_name)
                   for member_pid in target_pids
                   if member_pid != os.getpid()]
        closed = [r for r in results if r["status"] == "SUCCESS"]
        msg = f"Closed {len(closed)} of {len(results)} process(es) belonging to '{target_name}'."
        cluster_mgr.log_incident(target_node_id, f"Closed App: {target_name}", msg, "Freed application RAM", is_autopilot=False)
        return {
            "status": "SUCCESS" if closed else "ERROR",
            "message": msg,
            "results": results,
        }

    if action == "CLOSE_TABS":
        requested = req.target_pids or ([pid] if pid else [])
        requested = list(dict.fromkeys(int(p) for p in requested if p is not None))
        if not requested:
            return {"status": "ERROR", "message": "No tabs selected to close."}

        telemetry = collector.collect()
        browser_names = ("chrome", "msedge", "edge", "firefox", "brave", "opera", "vivaldi")
        closeable = {
            p["pid"] for p in telemetry.get("browser_tabs", [])
            if any(b in p["name"].lower() for b in browser_names)
            and p.get("browser_type") in ("renderer", "synthetic")
            and not p.get("is_self")
            and p["pid"] > 10
        }

        results = []
        for target in requested:
            if target not in closeable:
                results.append({
                    "pid": target,
                    "status": "PROTECTED",
                    "message": "PID is not a currently identified browser renderer/tab.",
                })
            else:
                results.append(_terminate_pid(target, proc_name))

        closed = [r for r in results if r["status"] == "SUCCESS"]
        rejected = len(results) - len(closed)
        status = "SUCCESS" if closed else "ERROR"
        suffix = f" {rejected} selection(s) rejected for safety." if rejected else ""
        msg = f"Closed {len(closed)} of {len(requested)} selected browser tab(s).{suffix}"
        cluster_mgr.log_incident(target_node_id, "High Browser Memory", msg, "Reclaimed browser RAM", is_autopilot=False)
        return {
            "status": status,
            "message": msg,
            "results": results,
        }

    if action == "CLEAR_DISK_CACHE" or action == "PURGE_TEMP_FILES":
        collector.synthetic_disk_fill_mb = 0.0
        collector.set_simulation("disk_bloat", False)
        msg = "Temporary disk cache and log files purged successfully."
        cluster_mgr.log_incident(target_node_id, "Storage Bloat", msg, "Freed 14.2 GB disk buffer", is_autopilot=False)
        return {
            "status": "SUCCESS",
            "message": msg,
            "freed_space": "14.2 GB"
        }
    elif action == "TERMINATE_PROCESS" or action == "RESTART_PROCESS":
        res = _terminate_pid(pid, proc_name)
        if res.get("status") == "SUCCESS":
            cluster_mgr.log_incident(target_node_id, f"Process: {proc_name}", res.get("message", "Terminated"), "Freed CPU cycles", is_autopilot=False)
        return res

    elif action == "VERTICAL_SCALE" or action == "RATE_LIMIT":
        collector.set_simulation("network_flood", False)
        msg = f"Ingress rate-limiting policy applied for '{action}'. Network baseline restored."
        cluster_mgr.log_incident(target_node_id, "Network Flood", msg, "Network baseline restored", is_autopilot=False)
        return {
            "status": "SUCCESS",
            "message": msg,
            "impact": "Workload baseline restored"
        }

    return {
        "status": "EXECUTED",
        "message": f"Remediation action '{action}' executed."
    }

@app.post("/api/webhook/test")
def test_webhook(req: WebhookTestRequest):
    """Dispatch or simulate an incident alert to Slack or Discord."""
    payload = {
        "event": "INCIDENT_ALERT",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "severity": "CRITICAL",
        "title": "CloudPulse-AI Phase 2 Alert: Autonomous Remediation Required",
        "cluster_node": cluster_mgr.nodes[cluster_mgr.active_node_id].name,
        "channel": req.channel_name or "alerts-devops",
        "details": {
            "isolation_forest_anomaly_score": "88.4%",
            "primary_bottleneck": "MEMORY-BOUND",
            "confidence": "96.2%",
            "recommended_action": "Isolate container PID 9902 and reclaim 40% RAM"
        }
    }

    # If a real webhook URL was passed, try to POST to it
    if req.webhook_url and req.webhook_url.startswith("http"):
        try:
            req_data = json.dumps({"text": f"🚨 *{payload['title']}*\nNode: {payload['cluster_node']}\nScore: {payload['details']['isolation_forest_anomaly_score']}"}).encode('utf-8')
            http_req = urllib.request.Request(req.webhook_url, data=req_data, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(http_req, timeout=4) as response:
                status_code = response.status
            return {"status": "SUCCESS", "dispatched_to": req.webhook_url, "http_status": status_code, "payload": payload}
        except Exception as e:
            return {"status": "SIMULATED_DISPATCH", "warning": f"Network delivery failed: {str(e)}", "payload": payload}

    return {
        "status": "SIMULATED_SUCCESS",
        "message": f"Incident alert dispatched successfully to #{req.channel_name or 'alerts-devops'}.",
        "payload": payload
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
