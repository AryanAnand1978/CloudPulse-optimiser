from typing import Dict, Any

class WorkloadSimulator:
    """
    Cloud Workload Stress Sandbox.
    Allows researchers to inject synthetic failure modes and test live Root Cause Analysis.
    """
    def __init__(self, collector):
        self.collector = collector

    def toggle_simulation(self, sim_type: str, enable: bool) -> Dict[str, Any]:
        valid_types = ["cpu_spike", "memory_leak", "disk_bloat", "network_flood"]
        if sim_type not in valid_types:
            return {"error": f"Invalid simulation type. Must be one of {valid_types}"}
            
        self.collector.set_simulation(sim_type, enable)
        return {
            "simulation": sim_type,
            "active": enable,
            "current_simulations": list(self.collector.active_simulations)
        }

    def reset_all(self) -> Dict[str, Any]:
        self.collector.active_simulations.clear()
        self.collector.synthetic_ram_offset_mb = 0.0
        self.collector.synthetic_disk_fill_mb = 0.0
        return {"status": "ALL_SIMULATIONS_CLEARED"}
