import numpy as np
from sklearn.ensemble import IsolationForest
from typing import Dict, List, Any, Optional

class MLEngine:
    """
    Phase 2 Advanced Machine Learning & Causal AI Engine.
    Provides:
      1. Multivariate Anomaly Detection using Isolation Forests.
      2. 2D Decision Boundary generation for UI visual bubble plotting.
      3. Explainable AI (XAI) feature importance attribution (SHAP-inspired).
      4. Dynamic Causal Graph Node & Edge discovery.
      5. FinOps Cloud Cost & Right-Sizing optimization engine.
    """

    def __init__(self, history_limit: int = 120):
        self.history_limit = history_limit
        self.feature_history: List[List[float]] = []
        
        # Pre-seed model with baseline nominal data anchors so it's ready from first tick
        rng = np.random.RandomState(42)
        base_cpu = rng.normal(loc=25.0, scale=8.0, size=80).clip(5.0, 55.0)
        base_mem = rng.normal(loc=58.0, scale=6.0, size=80).clip(35.0, 75.0)
        base_io = rng.exponential(scale=3.0, size=80).clip(0.1, 15.0)
        base_net = rng.exponential(scale=2.0, size=80).clip(0.1, 12.0)
        
        for c, m, i, n in zip(base_cpu, base_mem, base_io, base_net):
            self.feature_history.append([float(c), float(m), float(i), float(n)])

        self.model = IsolationForest(
            n_estimators=45,
            contamination=0.04,
            random_state=42,
            warm_start=False
        )
        self.ema_anomaly_score: Optional[float] = None
        self.anomaly_start_time: Optional[float] = None
        self.SUSTAINED_ANOMALY_SECONDS = 7.0
        self._fit_model()

    def _fit_model(self):
        """Fit Isolation Forest on current history buffer."""
        if len(self.feature_history) >= 20:
            X = np.array(self.feature_history[-self.history_limit:])
            self.model.fit(X)

    def classify_telemetry(self, telemetry: Dict[str, Any]) -> Dict[str, Any]:
        """
        Multivariate ML Anomaly Classification & Feature Attribution.
        Replaces static threshold comparisons with:
          1. Isolation Forest decision function anomaly scoring with EMA smoothing.
          2. Persistence dwell timer (anomalies must persist >= 12s to trigger alerts).
          3. Dynamic moving-window Z-score statistical deviations from telemetry history.
          4. Explainable AI (XAI) feature attribution ranking.
        """
        import time as _time
        now = _time.time()
        cpu = float(telemetry["cpu"]["total_percent"])
        mem = float(telemetry["memory"]["percent"])
        io = float(telemetry["disk"]["read_speed_mbps"] + telemetry["disk"]["write_speed_mbps"])
        net = float(telemetry["network"]["recv_speed_mbps"] + telemetry["network"]["send_speed_mbps"])

        # Append observation to online buffer and re-fit periodically
        curr_vector = [cpu, mem, io, net]
        self.feature_history.append(curr_vector)
        if len(self.feature_history) > self.history_limit * 2:
            self.feature_history = self.feature_history[-self.history_limit:]
            self._fit_model()

        # 1. Isolation Forest Anomaly Scoring
        X_sample = np.array([curr_vector])
        raw_score = float(self.model.decision_function(X_sample)[0])  # Negative = more anomalous
        prediction = int(self.model.predict(X_sample)[0])  # -1 for anomaly, 1 for normal

        # Normalize score into a friendly 0.0 - 100.0% severity gauge
        instant_anomaly_pct = float(np.clip((0.15 - raw_score) / 0.45 * 100.0, 0.0, 100.0))

        # Exponential Moving Average (EMA) smoothing to eliminate single-tick jitter
        if self.ema_anomaly_score is None:
            self.ema_anomaly_score = instant_anomaly_pct
        else:
            self.ema_anomaly_score = float(np.clip(0.22 * instant_anomaly_pct + 0.78 * self.ema_anomaly_score, 0.0, 100.0))
        smoothed_anomaly_pct = round(self.ema_anomaly_score, 1)

        # Persistence Dwell-Time Filter:
        # Check if an active simulation is present (simulations trigger immediately for testing)
        has_sim = bool(telemetry.get("active_simulations", []))
        is_candidate = bool(prediction == -1 or smoothed_anomaly_pct >= 58.0)

        if is_candidate:
            if self.anomaly_start_time is None:
                self.anomaly_start_time = now
            anomaly_duration = round(now - self.anomaly_start_time, 1)
        else:
            self.anomaly_start_time = None
            anomaly_duration = 0.0

        # Anomaly is confirmed ONLY if sustained for >= SUSTAINED_ANOMALY_SECONDS or an active simulation is on
        is_anomaly = bool(has_sim or (is_candidate and anomaly_duration >= self.SUSTAINED_ANOMALY_SECONDS))

        # 2. Dynamic Baseline Learning & Z-Scores from moving historical buffer
        history_arr = np.array(self.feature_history[-60:])
        cpu_mean = float(np.mean(history_arr[:, 0]))
        cpu_std = max(2.5, float(np.std(history_arr[:, 0])))
        z_cpu = float((cpu - cpu_mean) / cpu_std)

        mem_mean = float(np.mean(history_arr[:, 1]))
        mem_std = max(2.0, float(np.std(history_arr[:, 1])))
        z_mem = float((mem - mem_mean) / mem_std)

        io_mean = float(np.mean(history_arr[:, 2]))
        io_std = max(1.2, float(np.std(history_arr[:, 2])))
        z_io = float((io - io_mean) / io_std)

        net_mean = float(np.mean(history_arr[:, 3]))
        net_std = max(1.2, float(np.std(history_arr[:, 3])))
        z_net = float((net - net_mean) / net_std)

        # 3. Dynamic Decision Bubble with realistic nominal operating bounds
        cpu_median = float(np.median(history_arr[:, 0]))
        mem_median = float(np.median(history_arr[:, 1]))
        bubble_center_x = max(20.0, min(45.0, cpu_median))
        bubble_center_y = max(40.0, min(70.0, mem_median))
        safe_radius_x = max(35.0, min(50.0, float(np.std(history_arr[:, 0]) * 2.8)))
        safe_radius_y = max(25.0, min(40.0, float(np.std(history_arr[:, 1]) * 2.5)))

        dist_x = (cpu - bubble_center_x) / safe_radius_x
        dist_y = (mem - bubble_center_y) / safe_radius_y
        distance_from_center = float(np.sqrt(dist_x ** 2 + dist_y ** 2))
        in_safe_zone = bool(distance_from_center <= 1.0 and not is_anomaly)

        # 4. Explainable AI (XAI) Attribution
        # Dynamic positive deviations relative to baseline
        devs = {
            "STORAGE": max(0.0, z_io),
            "NETWORK": max(0.0, z_net),
            "CPU": max(0.0, z_cpu),
            "MEMORY": max(0.0, z_mem),
        }
        total_dev = sum(devs.values())

        name_map = {
            "MEMORY": "Memory Footprint",
            "CPU": "CPU Core Workload",
            "STORAGE": "Storage I/O Speed",
            "NETWORK": "Network Ingress"
        }

        raw_val_map = {
            "CPU": cpu,
            "MEMORY": mem,
            "STORAGE": io,
            "NETWORK": net
        }

        # If overall deviation is minor (normal small task or idle), keep all features NOMINAL (green)
        if total_dev <= 0.6:
            feature_importance = [
                {"feature": "Memory Footprint", "key": "MEMORY", "weight": 35.0, "status": "NOMINAL"},
                {"feature": "CPU Core Workload", "key": "CPU", "weight": 30.0, "status": "NOMINAL"},
                {"feature": "Storage I/O Speed", "key": "STORAGE", "weight": 20.0, "status": "NOMINAL"},
                {"feature": "Network Ingress", "key": "NETWORK", "weight": 15.0, "status": "NOMINAL"},
            ]
            dominant_culprit = "NONE"
        else:
            sorted_devs = sorted(devs.items(), key=lambda kv: kv[1], reverse=True)
            feature_importance = []
            for k, v in sorted_devs:
                weight = round((v / total_dev) * 100.0, 1)
                raw_val = raw_val_map.get(k, 0.0)

                # Determine accurate status reflecting real system load:
                if k == "MEMORY":
                    if mem >= 85.0 or (mem >= 80.0 and v >= 1.5):
                        feat_status = "CRITICAL"
                    elif mem >= 78.0 or v >= 1.2:
                        feat_status = "ELEVATED"
                    else:
                        feat_status = "NOMINAL"
                elif k == "CPU":
                    if cpu >= 80.0 or (cpu >= 70.0 and v >= 2.0):
                        feat_status = "CRITICAL"
                    elif cpu >= 50.0 or v >= 1.5:
                        feat_status = "ELEVATED"
                    else:
                        feat_status = "NOMINAL"
                elif k == "STORAGE":
                    if raw_val >= 40.0 or v >= 2.5:
                        feat_status = "CRITICAL"
                    elif raw_val >= 15.0 or v >= 1.5:
                        feat_status = "ELEVATED"
                    else:
                        feat_status = "NOMINAL"
                elif k == "NETWORK":
                    if raw_val >= 40.0 or v >= 2.5:
                        feat_status = "CRITICAL"
                    elif raw_val >= 15.0 or v >= 1.5:
                        feat_status = "ELEVATED"
                    else:
                        feat_status = "NOMINAL"
                else:
                    feat_status = "NOMINAL"

                feature_importance.append({
                    "feature": name_map[k],
                    "key": k,
                    "weight": weight,
                    "status": feat_status
                })

            top_k, top_dev = sorted_devs[0]
            # Culprit is only declared if deviation is substantial and anomaly is sustained
            dominant_culprit = top_k if (top_dev >= 2.0 or is_anomaly) else "NONE"

        # Severity determined dynamically by smoothed Anomaly Score, peak Z-score, and persistence
        max_z = max(z_cpu, z_mem, z_io, z_net)
        if is_anomaly and (smoothed_anomaly_pct >= 75.0 or max_z >= 3.2):
            severity = "CRITICAL"
        elif is_anomaly or (smoothed_anomaly_pct >= 55.0 and max_z >= 2.2):
            severity = "WARNING"
        else:
            severity = "NORMAL"

        return {
            "is_anomaly": is_anomaly,
            "anomaly_score": smoothed_anomaly_pct,
            "anomaly_duration": anomaly_duration,
            "is_sustained": is_anomaly,
            "confidence": round(min(98.5, 75.0 + smoothed_anomaly_pct * 0.23), 1),
            "severity": severity,
            "dominant_culprit": dominant_culprit,
            "top_culprit": feature_importance[0]["feature"],
            "feature_importance": feature_importance,
            "z_scores": {
                "cpu": round(z_cpu, 2),
                "memory": round(z_mem, 2),
                "storage": round(z_io, 2),
                "network": round(z_net, 2)
            },
            "decision_bubble": {
                "cx": round(bubble_center_x, 1),
                "cy": round(bubble_center_y, 1),
                "rx": round(safe_radius_x, 1),
                "ry": round(safe_radius_y, 1),
                "in_safe_zone": in_safe_zone,
                "distance_ratio": round(distance_from_center, 2)
            },
            "live_point": {"x": round(cpu, 1), "y": round(mem, 1)},
            "cpu": cpu,
            "mem": mem,
            "io": io,
            "net": net
        }

    def analyze(self, telemetry: Dict[str, Any], rca_result: Dict[str, Any], classification: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Run ML anomaly scoring, XAI attribution, causal graphs, and FinOps."""
        if classification is None:
            classification = self.classify_telemetry(telemetry)

        # 4. Interactive Causal Graph Topology & Root-Cause Path
        causal_graph = self._build_causal_graph(
            rca_result,
            classification["cpu"],
            classification["mem"],
            classification["io"],
            classification["net"]
        )

        # 5. FinOps Cloud Cost Engine & Right-Sizing
        finops = self._compute_finops(telemetry, classification["cpu"], classification["mem"])

        return {
            "ml_anomaly": {
                "score": classification["anomaly_score"],
                "is_anomaly": classification["is_anomaly"],
                "confidence": classification["confidence"],
                "classification": "ANOMALOUS_REGIME" if classification["is_anomaly"] else "STABLE_BASELINE",
                "live_point": classification["live_point"],
                "decision_bubble": classification["decision_bubble"]
            },
            "explainable_ai": {
                "top_culprit": classification["top_culprit"],
                "features": classification["feature_importance"]
            },
            "causal_graph": causal_graph,
            "finops": finops
        }

    def _build_causal_graph(self, rca: Dict[str, Any], cpu: float, mem: float, io: float, net: float) -> Dict[str, Any]:
        """Construct a live directed graph topology with highlighted root-cause cascade."""
        bottleneck = rca.get("bottleneck_type", "OPTIMAL")

        # Define 5 system nodes
        nodes = [
            {"id": "storage", "label": "Storage Subsystem", "type": "RESOURCE", "state": "NOMINAL", "metric": f"{io:.1f} MB/s"},
            {"id": "network", "label": "Network Gateway", "type": "RESOURCE", "state": "NOMINAL", "metric": f"{net:.1f} MB/s"},
            {"id": "memory", "label": "Memory Manager", "type": "RESOURCE", "state": "NOMINAL", "metric": f"{mem:.1f}%"},
            {"id": "cpu", "label": "CPU Execution Engine", "type": "COMPUTE", "state": "NOMINAL", "metric": f"{cpu:.1f}%"},
            {"id": "app_health", "label": "Application Service Mesh", "type": "SERVICE", "state": "NOMINAL", "metric": f"{rca.get('health_score', 100):.0f} Health"}
        ]

        edges = [
            {"from": "storage", "to": "cpu", "label": "I/O Wait States", "active": False},
            {"from": "network", "to": "cpu", "label": "Packet Softirqs", "active": False},
            {"from": "memory", "to": "app_health", "label": "OOM Thrashing", "active": False},
            {"from": "cpu", "to": "app_health", "label": "Thread Starvation", "active": False},
        ]

        # Apply causal state highlighting based on discovered bottleneck
        node_map = {n["id"]: n for n in nodes}

        if bottleneck == "STORAGE-BOUND":
            node_map["storage"]["state"] = "ROOT_CAUSE"
            node_map["cpu"]["state"] = "SYMPTOM"
            node_map["app_health"]["state"] = "DEGRADED"
            edges[0]["active"] = True  # storage -> cpu
            edges[3]["active"] = True  # cpu -> app_health

        elif bottleneck == "NETWORK-BOUND":
            node_map["network"]["state"] = "ROOT_CAUSE"
            node_map["cpu"]["state"] = "SYMPTOM"
            node_map["app_health"]["state"] = "DEGRADED"
            edges[1]["active"] = True  # network -> cpu
            edges[3]["active"] = True  # cpu -> app_health

        elif bottleneck == "MEMORY-BOUND":
            node_map["memory"]["state"] = "ROOT_CAUSE"
            node_map["app_health"]["state"] = "DEGRADED"
            edges[2]["active"] = True  # memory -> app_health

        elif bottleneck == "CPU-BOUND":
            node_map["cpu"]["state"] = "ROOT_CAUSE"
            node_map["app_health"]["state"] = "DEGRADED"
            edges[3]["active"] = True  # cpu -> app_health

        return {
            "root_cause_node": bottleneck,
            "nodes": nodes,
            "edges": edges
        }

    def _compute_finops(self, telemetry: Dict[str, Any], cpu: float, mem: float) -> Dict[str, Any]:
        """Compute live cloud spend, wasted capacity cost, and right-sizing ROI."""
        # Simulated instance footprint: assume standard AWS EC2 c5.2xlarge ($0.34/hr, ~$248.20/mo)
        # or t3.xlarge ($0.1664/hr, ~$121.50/mo) as baseline deployment
        current_tier = "AWS t3.xlarge (4 vCPU, 16 GB)"
        monthly_cost = 121.50

        # Wasted idle ratio is portion of under-utilized capacity
        avg_utilization = (cpu + mem) / 2.0
        idle_ratio = max(0.0, (100.0 - avg_utilization) / 100.0)
        wasted_monthly_spend = round(monthly_cost * idle_ratio * 0.72, 2)

        if avg_utilization < 35.0:
            recommended_tier = "AWS t3.medium (2 vCPU, 4 GB)"
            new_monthly_cost = 30.37
            monthly_savings = round(monthly_cost - new_monthly_cost, 2)
            sizing_action = "DOWNSIZE_RECOMMENDED"
            explanation = f"Host average workload is {avg_utilization:.1f}%. Downsizing to t3.medium safely preserves headroom while eliminating waste."
        elif avg_utilization > 85.0:
            recommended_tier = "AWS c5.2xlarge (8 vCPU, 16 GB)"
            new_monthly_cost = 248.20
            monthly_savings = 0.0
            sizing_action = "SCALE_UP_RECOMMENDED"
            explanation = f"Heavy sustained saturation ({avg_utilization:.1f}%). Upgrade tier to prevent service degradation."
        else:
            recommended_tier = "Current Tier is Optimal"
            monthly_savings = 0.0
            sizing_action = "OPTIMAL_SIZING"
            explanation = f"Current utilization ({avg_utilization:.1f}%) matches provisioned instance boundaries."

        return {
            "current_tier": current_tier,
            "estimated_monthly_bill": monthly_cost,
            "wasted_monthly_spend": wasted_monthly_spend,
            "recommended_tier": recommended_tier,
            "monthly_savings_potential": monthly_savings,
            "sizing_action": sizing_action,
            "recommendation_reason": explanation
        }
