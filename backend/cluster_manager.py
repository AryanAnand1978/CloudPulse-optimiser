import time
import copy
from typing import Dict, List, Any, Optional

class ClusterNode:
    def __init__(self, node_id: str, name: str, role: str, instance_type: str, is_local: bool = False):
        self.node_id = node_id
        self.name = name
        self.role = role
        self.instance_type = instance_type
        self.is_local = is_local
        self.active_simulations: List[str] = []
        self.anomaly_sustained_since: Optional[float] = None
        
        # Synthetic offsets for simulated nodes
        self.base_cpu = 18.0 if role == "WEB" else (28.0 if role == "DB" else 22.0)
        self.base_mem = 48.0 if role == "WEB" else (64.0 if role == "DB" else 52.0)
        self.sim_ram_offset = 0.0
        self.sim_disk_offset = 0.0

    def generate_telemetry(self, local_telemetry: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate telemetry for this node (or return real local telemetry if local)."""
        if self.is_local and local_telemetry:
            # Enrich with node metadata
            telem = copy.deepcopy(local_telemetry)
            telem["node_id"] = self.node_id
            telem["node_name"] = self.name
            telem["node_role"] = self.role
            telem["instance_type"] = self.instance_type
            return telem

        # Simulated node dynamic telemetry
        now = time.time()
        sine_tick = np_sin = (time.time() % 60.0) / 60.0 * 6.28
        cpu = self.base_cpu + (3.0 * (1.0 if sine_tick < 3.14 else -1.0))
        mem = self.base_mem + self.sim_ram_offset
        
        disk_write = 1.2
        disk_read = 0.8
        net_recv = 2.4
        net_send = 3.1

        # Apply simulations
        if "cpu_spike" in self.active_simulations:
            cpu = min(98.5, cpu + 68.0)
        if "memory_leak" in self.active_simulations:
            self.sim_ram_offset += 2.5
            mem = min(96.0, mem + self.sim_ram_offset)
        if "disk_bloat" in self.active_simulations:
            disk_write += 46.0
            self.sim_disk_offset += 1.2
        if "network_flood" in self.active_simulations:
            net_recv += 84.0

        cpu = round(min(99.0, max(5.0, cpu)), 1)
        mem = round(min(98.0, max(10.0, mem)), 1)
        total_ram_mb = 16384.0
        used_ram_mb = round(total_ram_mb * (mem / 100.0), 1)

        processes = [
            {"pid": 1024, "name": f"{self.role.lower()}_core_service", "cpu_percent": round(cpu * 0.55, 1), "memory_percent": round(mem * 0.45, 1), "memory_mb": round(used_ram_mb * 0.45, 1), "browser_type": None, "synthetic": False, "is_self": False},
            {"pid": 1025, "name": "nginx_reverse_proxy" if self.role == "WEB" else "postgres_worker", "cpu_percent": 4.2, "memory_percent": 8.5, "memory_mb": 1390.0, "browser_type": None, "synthetic": False, "is_self": False},
        ]
        if "cpu_spike" in self.active_simulations:
            processes.insert(0, {"pid": 9901, "name": "cloud_benchmark_stress.exe", "cpu_percent": 74.8, "memory_percent": 4.2, "memory_mb": 340.0, "browser_type": None, "synthetic": True, "is_self": False})
        if "memory_leak" in self.active_simulations:
            processes.insert(0, {"pid": 9902, "name": "chromebrowser_node_worker.exe", "cpu_percent": 18.5, "memory_percent": 38.0, "memory_mb": round(used_ram_mb * 0.4, 1), "browser_type": "synthetic", "synthetic": True, "is_self": False})

        return {
            "timestamp": now,
            "node_id": self.node_id,
            "node_name": self.name,
            "node_role": self.role,
            "instance_type": self.instance_type,
            "cpu": {"total_percent": cpu, "cores": [cpu, cpu, cpu, cpu], "core_count": 4},
            "memory": {"total_mb": total_ram_mb, "used_mb": used_ram_mb, "percent": mem, "available_mb": round(total_ram_mb - used_ram_mb, 1)},
            "disk": {"total_gb": 256.0, "used_gb": round(140.0 + self.sim_disk_offset, 1), "free_gb": round(256.0 - 140.0 - self.sim_disk_offset, 1), "percent": round(((140.0 + self.sim_disk_offset) / 256.0) * 100.0, 1), "read_speed_mbps": disk_read, "write_speed_mbps": disk_write},
            "network": {"send_speed_mbps": net_send, "recv_speed_mbps": net_recv, "send_speed_kbps": round(net_send * 1024, 1), "recv_speed_kbps": round(net_recv * 1024, 1)},
            "processes": processes,
            "top_memory": processes,
            "top_applications": [],
            "browser_tabs": [p for p in processes if p.get("browser_type") == "synthetic"],
            "active_simulations": list(self.active_simulations)
        }


class ClusterManager:
    """
    Phase 2 Multi-Node Cluster & Autopilot Orchestrator.
    Manages node states, cluster aggregate health, and automated self-healing loops.
    """
    def __init__(self):
        self.nodes: Dict[str, ClusterNode] = {
            "node-local": ClusterNode("node-local", "Local Host Workstation", "HOST", "Bare Metal Laptop", is_local=True),
            "node-web-01": ClusterNode("node-web-01", "Web Ingress Tier (Nginx)", "WEB", "AWS t3.large (2 vCPU, 8 GB)"),
            "node-db-primary": ClusterNode("node-db-primary", "Primary Database Cluster", "DB", "AWS c5.2xlarge (8 vCPU, 16 GB)"),
            "node-worker-01": ClusterNode("node-worker-01", "Async Worker Pool", "WORKER", "AWS t3.medium (2 vCPU, 4 GB)"),
        }
        self.active_node_id = "node-local"
        self.autopilot_enabled = False
        self.incident_history: List[Dict[str, Any]] = []

    def get_node_list(self) -> List[Dict[str, Any]]:
        return [
            {
                "node_id": n.node_id,
                "name": n.name,
                "role": n.role,
                "instance_type": n.instance_type,
                "is_local": n.is_local,
                "active_simulations": list(n.active_simulations),
            }
            for n in self.nodes.values()
        ]

    def set_active_node(self, node_id: str) -> bool:
        if node_id in self.nodes:
            self.active_node_id = node_id
            return True
        return False

    def log_incident(self, node_id: str, issue: str, action: str, impact: str, is_autopilot: bool = False):
        """Append to the audit incident history."""
        self.incident_history.insert(0, {
            "id": f"inc_{int(time.time() * 1000)}",
            "timestamp": time.strftime("%H:%M:%S"),
            "node_id": node_id,
            "node_name": self.nodes.get(node_id, self.nodes["node-local"]).name,
            "issue": issue,
            "action": action,
            "impact": impact,
            "type": "AUTONOMOUS_HEAL" if is_autopilot else "MANUAL_FIX",
            "status": "RESOLVED"
        })
        if len(self.incident_history) > 30:
            self.incident_history = self.incident_history[:30]

    def evaluate_autopilot(self, node_id: str, rca: Dict[str, Any], ml_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Check if Autopilot should trigger automated self-healing.
        If bottleneck/anomaly has persisted for > 3.0s, automatically remediates.
        """
        if not self.autopilot_enabled:
            return None

        node = self.nodes.get(node_id)
        if not node:
            return None

        bottleneck = rca.get("bottleneck_type", "OPTIMAL")
        is_anomaly = ml_data.get("ml_anomaly", {}).get("is_anomaly", False)

        if bottleneck != "OPTIMAL" or is_anomaly:
            now = time.time()
            if node.anomaly_sustained_since is None:
                node.anomaly_sustained_since = now
                return None

            # Check if condition has sustained for 3.0+ seconds
            if now - node.anomaly_sustained_since >= 3.0:
                node.anomaly_sustained_since = None
                
                # Formulate and execute autopilot healing
                action_desc = "Auto-remediation executed"
                impact_desc = "System restored to nominal baseline"
                
                if "cpu_spike" in node.active_simulations or bottleneck == "CPU-BOUND":
                    node.active_simulations = [s for s in node.active_simulations if s != "cpu_spike"]
                    action_desc = "Autopilot throttled runaway compute workload (PID 9901)"
                    impact_desc = "Frees 74.8% CPU cycles"
                elif "memory_leak" in node.active_simulations or bottleneck == "MEMORY-BOUND":
                    node.active_simulations = [s for s in node.active_simulations if s != "memory_leak"]
                    node.sim_ram_offset = 0.0
                    action_desc = "Autopilot isolated and recycled leaking container tab (PID 9902)"
                    impact_desc = "Reclaims 40% memory capacity"
                elif "disk_bloat" in node.active_simulations or bottleneck == "STORAGE-BOUND":
                    node.active_simulations = [s for s in node.active_simulations if s != "disk_bloat"]
                    node.sim_disk_offset = 0.0
                    action_desc = "Autopilot purged transient storage buffer & rotated logs"
                    impact_desc = "Freed 14.2 GB disk buffer"
                elif "network_flood" in node.active_simulations or bottleneck == "NETWORK-BOUND":
                    node.active_simulations = [s for s in node.active_simulations if s != "network_flood"]
                    action_desc = "Autopilot enforced ingress rate-limiting policy"
                    impact_desc = "Ingress baseline restored"

                self.log_incident(node_id, f"Persistent {bottleneck} Bottleneck", action_desc, impact_desc, is_autopilot=True)
                return {
                    "healed": True,
                    "action": action_desc,
                    "impact": impact_desc,
                    "node_id": node_id
                }
        else:
            node.anomaly_sustained_since = None

        return None
