import os
import time
import psutil
from collections import deque
from typing import Dict, List, Any, Optional

# Process names that indicate a web browser (child processes share the parent's name).
# Process names that indicate a web browser (child processes share the parent's name).
# Note: Do not use "edge" because it matches "msedgewebview2.exe" (Windows Search/Widgets)
# and "EdgeGameAssist.exe", which are Windows OS UI components, not user browser tabs.
BROWSER_NAME_HINTS = ("chrome.exe", "chrome", "msedge.exe", "msedge", "firefox", "brave", "opera", "vivaldi")

def is_browser_process(name: str) -> bool:
    lowered = name.lower()
    if "webview" in lowered or "gameassist" in lowered:
        return False
    return any(b in lowered for b in BROWSER_NAME_HINTS)

APPLICATION_LAUNCHER_NAMES = {
    "explorer.exe", "explorer", "cmd.exe", "cmd", "powershell.exe",
    "powershell", "pwsh.exe", "pwsh", "conhost.exe", "conhost",
    "services.exe", "services", "svchost.exe", "svchost",
    "system", "systemd", "init", "memcompression", "memcompression.exe",
}

# OEM vendor / hardware-companion services that clutter the process table but
# are effectively system infrastructure the user cannot (and should not) kill.
OEM_SERVICE_NAMES = {
    # Intel
    "iastoriconlaunch", "iastoricon", "intelaudioservice",
    "iastoriconlaunch.exe", "iastoricon.exe", "intelaudioservice.exe",
    # Realtek / Waves / Nahimic audio OEM
    "rtkauduservice64", "rtkauduservice64.exe", "rtkauduservice",
    "wavesmaxximapc", "wavesmaxximapc.exe", "nahimicservice",
    "nahimicservice.exe", "maxxaudiopro", "maxxaudiopro.exe",
    # HP
    "hpcommrecovery", "hpcommrecovery.exe", "hpsupportassistant",
    "hpsupportassistant.exe",
    # Lenovo
    "lenovovantageservice", "lenovovantageservice.exe",
    # Generic OEM helpers
    "aaborkerhelper", "aaborkerhelper.exe",
}

def is_oem_service(name: str) -> bool:
    """Return True if process is a vendor/OEM background service."""
    n = name.lower()
    if n in OEM_SERVICE_NAMES:
        return True
    if n.startswith(("dell", "waves", "hp", "lenovo", "asus", "acer", "intel", "realtek", "rtk", "nv", "nvidia", "amd", "radeon", "synaptics", "elan")):
        return True
    if "supportassist" in n or "techhub" in n or "maxxaudio" in n or "nahimic" in n or "expressconnect" in n or "ecdbwm" in n or "killer" in n:
        return True
    return False

# Normalized CPU % at or below which a process is treated as "not doing work".
IDLE_CPU_THRESHOLD = 0.5
# Combined CPU % below which a multi-process application group is treated as idle.
IDLE_APP_CPU_THRESHOLD = 1.5
# Combined CPU % above which an application group is considered actively in use.
IDLE_APP_ACTIVE_CPU_THRESHOLD = 3.0


def classify_browser_type(cmdline: Optional[List[str]], is_child: bool = False) -> str:
    """Classify a browser child process from its command line.

    Chromium and Firefox run one OS process per tab/role; they all share the
    same executable name, so the only way to tell a tab (renderer) apart from a
    GPU / network / crashpad / extension helper or the main window is the ``--type=`` flag
    (Chromium) or the ``-contentproc`` role token (Firefox).

    ``is_child`` should be True when the process's parent is also a browser
    process.  When the command line is empty/unreadable for a child, we return
    ``"unknown"`` (a helper of indeterminate type) instead of ``"main"``.

    Returns one of: renderer, extension, gpu, utility, crashpad, main, unknown.
    """
    if not cmdline:
        # Cannot read the command line.  If it is a child of another browser
        # process it is almost certainly a helper, NOT the main window.
        return "unknown" if is_child else "main"
    joined = " ".join(cmdline).lower()
    if not joined.strip():
        return "unknown" if is_child else "main"

    # Embedded webviews (e.g. Windows Search / Widgets) are not user tabs
    if "--embedded-browser-webview" in joined or "webview" in joined:
        return "utility"

    # Chromium extensions run as renderers with --extension-process.
    # Exclude them so only actual browser tabs are classified as "renderer".
    if "--extension-process" in joined or "--type=extension" in joined:
        return "extension"

    # Spare/pre-warmed renderers have no web page loaded
    if "--is-spare-renderer" in joined or "--spare-renderer" in joined:
        return "utility"

    # Chromium family (chrome / msedge / brave / opera / vivaldi)
    if "--type=renderer" in joined:
        return "renderer"
    if "--type=gpu-process" in joined:
        return "gpu"
    if "crashpad" in joined:
        return "crashpad"
    if "--type=utility" in joined or "--type=network" in joined:
        return "utility"

    # Firefox family (-contentproc with a trailing role token)
    if "-contentproc" in joined:
        if "tab" in joined:
            return "renderer"
        if "gpu" in joined:
            return "gpu"
        return "utility"

    if "--type=" in joined:
        return "utility"

    # No child-role flag.  If this process is a child of a browser process
    # it is an infrastructure helper (broker, crashpad handler spawned
    # without --type).  Only the top-level root is the real "main" window.
    if is_child:
        return "unknown"
    return "main"


class MetricsCollector:
    def __init__(self, history_size: int = 60):
        self.history_size = history_size
        self.history = deque(maxlen=history_size)
        self.last_net_io = psutil.net_io_counters()
        self.last_disk_io = psutil.disk_io_counters()
        self.last_time = time.time()
        
        # Synthetic simulator offsets (for workload sandbox injection)
        self.synthetic_cpu_offset = 0.0
        self.synthetic_ram_offset_mb = 0.0
        self.synthetic_disk_fill_mb = 0.0
        self.synthetic_net_flood_kbps = 0.0
        self.active_simulations: List[str] = []

        # Per-PID idle tracking: pid -> wall-clock timestamp it first went idle.
        self.process_idle_since: Dict[int, float] = {}
        # Application-level idle tracking: root_pid -> timestamp
        self.app_idle_since: Dict[int, float] = {}
        # Our own backend PID, so we never recommend terminating the server.
        self._own_pid = os.getpid()

    def set_simulation(self, sim_type: str, active: bool):
        if active and sim_type not in self.active_simulations:
            self.active_simulations.append(sim_type)
        elif not active and sim_type in self.active_simulations:
            self.active_simulations.remove(sim_type)

    def collect(self) -> Dict[str, Any]:
        current_time = time.time()
        time_delta = max(current_time - self.last_time, 0.5)
        self.last_time = current_time

        # 1. CPU Telemetry
        cpu_percent = psutil.cpu_percent(interval=None)
        cpu_per_core = psutil.cpu_percent(interval=None, percpu=True)
        cpu_count = psutil.cpu_count(logical=True) or 1
        
        # Apply synthetic CPU load if active
        if "cpu_spike" in self.active_simulations:
            cpu_percent = min(98.5, cpu_percent + 65.0)
            cpu_per_core = [min(99.0, c + 60.0) for c in cpu_per_core]

        # 2. Memory Telemetry
        mem = psutil.virtual_memory()
        ram_total_mb = round(mem.total / (1024 * 1024), 1)
        ram_used_mb = round(mem.used / (1024 * 1024), 1)
        
        if "memory_leak" in self.active_simulations:
            self.synthetic_ram_offset_mb += 120.0
            ram_used_mb = min(ram_total_mb * 0.96, ram_used_mb + self.synthetic_ram_offset_mb)
        else:
            self.synthetic_ram_offset_mb = max(0.0, self.synthetic_ram_offset_mb - 50.0)
            ram_used_mb = min(ram_total_mb * 0.96, ram_used_mb + self.synthetic_ram_offset_mb)
            
        ram_percent = round((ram_used_mb / ram_total_mb) * 100, 1)

        # 3. Disk Telemetry
        disk = psutil.disk_usage('/')
        disk_total_gb = round(disk.total / (1024 ** 3), 1)
        disk_used_gb = round(disk.used / (1024 ** 3), 1)
        
        if "disk_bloat" in self.active_simulations:
            self.synthetic_disk_fill_mb += 450.0
            added_gb = self.synthetic_disk_fill_mb / 1024
            disk_used_gb = min(disk_total_gb * 0.98, disk_used_gb + added_gb)

        disk_free_gb = round(disk_total_gb - disk_used_gb, 1)
        disk_percent = round((disk_used_gb / disk_total_gb) * 100, 1)

        current_disk_io = psutil.disk_io_counters()
        if current_disk_io and self.last_disk_io:
            read_bytes_sec = (current_disk_io.read_bytes - self.last_disk_io.read_bytes) / time_delta
            write_bytes_sec = (current_disk_io.write_bytes - self.last_disk_io.write_bytes) / time_delta
        else:
            read_bytes_sec, write_bytes_sec = 0.0, 0.0
        self.last_disk_io = current_disk_io

        if "disk_bloat" in self.active_simulations:
            write_bytes_sec += 45 * 1024 * 1024

        # 4. Network Telemetry
        current_net_io = psutil.net_io_counters()
        if current_net_io and self.last_net_io:
            bytes_sent_sec = (current_net_io.bytes_sent - self.last_net_io.bytes_sent) / time_delta
            bytes_recv_sec = (current_net_io.bytes_recv - self.last_net_io.bytes_recv) / time_delta
        else:
            bytes_sent_sec, bytes_recv_sec = 0.0, 0.0
        self.last_net_io = current_net_io

        if "network_flood" in self.active_simulations:
            bytes_recv_sec += 85 * 1024 * 1024

        # 5. Top Processes Telemetry (Filtered & Normalized)
        processes = self._get_top_processes(cpu_count)

        # Memory-ranked view of the REAL processes. RAM-reclamation analysis
        # (browser tabs, idle apps) must not rely on the CPU-sorted list, where
        # an idle 4 GB app sits below every busy 20 MB process and gets cut.
        top_memory = sorted(processes, key=lambda x: x["memory_mb"], reverse=True)[:10]

        # Group Electron/multi-process desktop applications before truncating.
        # This keeps VS Code's Code.exe + electron-nodejs children together.
        top_applications = self._build_application_groups(processes)

        # Inject synthetic process if simulation active
        if "cpu_spike" in self.active_simulations:
            processes.insert(0, {
                "pid": 9901,
                "name": "cloud_benchmark_stress.exe",
                "cpu_percent": 74.8,
                "memory_percent": 4.2,
                "memory_mb": 340.0,
                "status": "running",
                "idle_seconds": 0.0,
                "browser_type": None,
                "is_self": False,
                "synthetic": True,
            })
        if "memory_leak" in self.active_simulations:
            processes.insert(0, {
                "pid": 9902,
                "name": "chromebrowser_node_worker.exe",
                "cpu_percent": 18.5,
                "memory_percent": round((ram_used_mb * 0.4 / ram_total_mb) * 100, 1),
                "memory_mb": round(ram_used_mb * 0.4, 1),
                "status": "running",
                "idle_seconds": 0.0,
                # Treated as a renderer so the browser-tab remediation still
                # targets it (preserves the memory_leak demo path).
                "browser_type": "synthetic",
                "is_self": False,
                "synthetic": True,
            })

        browser_tabs = sorted(
            [p for p in processes
             if p.get("browser_type") in ("renderer", "synthetic") and not p.get("is_self")],
            key=lambda x: (x.get("memory_mb", 0.0), x.get("cpu_percent", 0.0)),
            reverse=True,
        )
        for index, tab in enumerate(browser_tabs, start=1):
            tab["rank"] = index

        snapshot = {
            "timestamp": time.time(),
            "cpu": {
                "total_percent": round(cpu_percent, 1),
                "cores": cpu_per_core,
                "core_count": cpu_count,
            },
            "memory": {
                "total_mb": ram_total_mb,
                "used_mb": ram_used_mb,
                "percent": ram_percent,
                "available_mb": round(ram_total_mb - ram_used_mb, 1),
            },
            "disk": {
                "total_gb": disk_total_gb,
                "used_gb": disk_used_gb,
                "free_gb": disk_free_gb,
                "percent": disk_percent,
                "read_speed_mbps": round(read_bytes_sec / (1024 * 1024), 2),
                "write_speed_mbps": round(write_bytes_sec / (1024 * 1024), 2),
            },
            "network": {
                "send_speed_kbps": round((bytes_sent_sec * 8) / 1024, 1),
                "recv_speed_kbps": round((bytes_recv_sec * 8) / 1024, 1),
                "send_speed_mbps": round(bytes_sent_sec / (1024 * 1024), 2),
                "recv_speed_mbps": round(bytes_recv_sec / (1024 * 1024), 2),
            },
            "processes": processes[:10],
            "top_memory": top_memory,
            "top_applications": top_applications,
            "browser_tabs": browser_tabs,
            "active_simulations": list(self.active_simulations)
        }
        
        self.history.append(snapshot)
        return snapshot

    def _resolve_application_root(self, pid: int, by_pid: Dict[int, Dict[str, Any]]) -> int:
        current = pid
        visited = set()
        while current not in visited:
            visited.add(current)
            info = by_pid.get(current)
            if not info:
                break
            parent_pid = info.get("ppid")
            parent = by_pid.get(parent_pid)
            if not parent:
                break
            parent_name = (parent.get("name") or "").lower()
            if parent_name in APPLICATION_LAUNCHER_NAMES:
                break
            current = parent_pid
        return current

    def _annotate_application_groups(self, procs: List[Dict[str, Any]]) -> None:
        by_pid = {p["pid"]: p for p in procs}
        for p in procs:
            root_pid = self._resolve_application_root(p["pid"], by_pid)
            root = by_pid.get(root_pid, p)
            p["application_root_pid"] = root_pid
            p["application_name"] = root.get("name", p["name"])
            p["application_is_root"] = p["pid"] == root_pid

    def _build_application_groups(self, procs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        groups: Dict[int, List[Dict[str, Any]]] = {}
        for p in procs:
            groups.setdefault(p["application_root_pid"], []).append(p)

        now = time.time()
        active_root_pids = set(groups.keys())
        self.app_idle_since = {k: v for k, v in self.app_idle_since.items() if k in active_root_pids}

        applications = []
        for root_pid, members in groups.items():
            root = next((p for p in members if p["pid"] == root_pid), members[0])
            total_cpu = round(min(100.0, sum(p.get("cpu_percent", 0.0) for p in members)), 1)

            # Application-level idle calculation:
            # Multi-process applications (VS Code, Electron) have background workers that
            # briefly spike for <1s. If the entire application's combined CPU is <= 1.5%,
            # it is idle. Only sustained active usage (> 3.0%) resets the idle timer.
            if total_cpu <= IDLE_APP_CPU_THRESHOLD:
                self.app_idle_since.setdefault(root_pid, now)
                app_idle_sec = round(now - self.app_idle_since[root_pid], 1)
            elif total_cpu >= IDLE_APP_ACTIVE_CPU_THRESHOLD:
                self.app_idle_since.pop(root_pid, None)
                app_idle_sec = 0.0
            else:
                # Moderate transient blip (1.5% - 3.0%): keep timer alive, don't reset
                app_idle_sec = round(now - self.app_idle_since.get(root_pid, now), 1)

            applications.append({
                "pid": root_pid,
                "name": root.get("name", "Application"),
                "memory_mb": round(sum(p.get("memory_mb", 0.0) for p in members), 1),
                "cpu_percent": total_cpu,
                "idle_seconds": app_idle_sec,
                "process_count": len(members),
                "member_pids": [p["pid"] for p in members],
                "is_self": any(p.get("is_self") for p in members),
                "browser_type": root.get("browser_type"),
                "synthetic": any(p.get("synthetic") for p in members),
            })
        applications.sort(key=lambda x: x["memory_mb"], reverse=True)
        return applications

    def _get_top_processes(self, cpu_count: int) -> List[Dict[str, Any]]:
        procs = []
        now = time.time()
        seen = set()

        # First pass: collect every process and remember browser PIDs so that
        # the second pass can decide if a browser process is a child of another
        # browser process (needed for accurate tab-vs-helper classification).
        browser_pids: set = set()
        raw_entries: list = []
        for p in psutil.process_iter(['pid', 'ppid', 'name', 'cpu_percent', 'memory_percent', 'memory_info', 'status']):
            try:
                info = p.info
                pid = info['pid']
                name = info['name'] or f"PID-{pid}"

                # Exclude System Idle Process (PID 0) which represents unused CPU
                if pid == 0 or "idle" in name.lower():
                    continue

                # Exclude OEM vendor services (Dell, Intel, Realtek, etc.)
                if is_oem_service(name):
                    continue

                is_browser = is_browser_process(name)
                if is_browser:
                    browser_pids.add(pid)

                raw_entries.append((p, info, name, is_browser))
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        # Second pass: build the final process list with accurate browser
        # child detection and classification.
        for p, info, name, is_browser in raw_entries:
            try:
                pid = info['pid']

                raw_cpu = info['cpu_percent'] or 0.0
                # Normalize CPU percent per process to 0-100% scale across cores
                norm_cpu = min(100.0, round(raw_cpu / cpu_count, 1))

                mem_mb = round((info['memory_info'].rss if info['memory_info'] else 0) / (1024 * 1024), 1)

                # Idle-time tracking: accumulate continuous wall-clock seconds a
                # process stays at/below the idle CPU threshold. Any activity
                # resets the timer. (First psutil sighting reads 0.0% CPU, so the
                # downstream seconds threshold guards against false positives.)
                seen.add(pid)
                if norm_cpu <= IDLE_CPU_THRESHOLD:
                    self.process_idle_since.setdefault(pid, now)
                    idle_seconds = round(now - self.process_idle_since[pid], 1)
                else:
                    self.process_idle_since.pop(pid, None)
                    idle_seconds = 0.0

                # Only pay the cmdline() cost for browser processes, where the
                # child role (renderer vs helper) actually matters.
                browser_type = None
                if is_browser:
                    # A browser process whose parent is also a browser process
                    # is a child (tab, GPU helper, utility, etc.).
                    ppid = info.get("ppid")
                    is_child = ppid in browser_pids
                    try:
                        browser_type = classify_browser_type(p.cmdline(), is_child=is_child)
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        # cmdline unreadable — if it is a child it is a helper,
                        # not a tab.
                        browser_type = "unknown" if is_child else "main"

                procs.append({
                    "pid": pid,
                    "name": name,
                    "cpu_percent": norm_cpu,
                    "memory_percent": round(info['memory_percent'] or 0.0, 1),
                    "memory_mb": mem_mb,
                    "status": info['status'] or "running",
                    "idle_seconds": idle_seconds,
                    "browser_type": browser_type,
                    "is_self": pid == self._own_pid,
                    "ppid": info.get("ppid"),
                    "application_root_pid": pid,
                    "application_name": name,
                    "application_is_root": True,
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        self._annotate_application_groups(procs)

        # Drop idle timers for processes that have exited, so a reused PID does
        # not inherit a stale idle age and the dict stays bounded.
        for dead_pid in [pid for pid in self.process_idle_since if pid not in seen]:
            del self.process_idle_since[dead_pid]

        # Sort by CPU usage descending
        procs.sort(key=lambda x: (x['cpu_percent'], x['memory_percent']), reverse=True)
        return procs
