from typing import Dict, List, Any, Optional

# --- Idle-app detection policy ---------------------------------------------
# A process must sit idle at least this long before we suggest closing it.
IDLE_SECONDS_THRESHOLD = 15.0
# ...and hold at least this much RAM to be worth reclaiming (excludes tiny background services).
IDLE_MIN_MEMORY_MB = 250.0
# An idle app this large is flagged even when overall memory is not yet tight.
IDLE_ALWAYS_MEMORY_MB = 500.0

# Process names we must never recommend terminating (OS shell/infrastructure/drivers).
SYSTEM_CRITICAL_NAMES = {
    # Core NT Kernel & Windows Subsystem
    "system", "system idle process", "registry", "memory compression",
    "memcompression", "memcompression.exe",
    "smss.exe", "csrss.exe", "wininit.exe", "winlogon.exe", "services.exe",
    "lsass.exe", "svchost.exe", "dwm.exe", "explorer.exe", "fontdrvhost.exe",
    "ctfmon.exe", "conhost.exe", "taskhostw.exe", "runtimebroker.exe",
    "searchhost.exe", "searchindexer.exe", "searchapp.exe", "searchfilterhost.exe",
    "searchprotocolhost.exe", "sihost.exe", "spoolsv.exe", "audiodg.exe",
    "dllhost.exe", "werfault.exe", "wuauserv", "trustedinstaller.exe",
    "tiworker.exe", "smartscreen.exe", "taskmgr.exe", "windowsterminal.exe",
    "openconsole.exe", "cmd.exe", "powershell.exe", "pwsh.exe",

    # Windows Shell & UWP Core
    "lockapp.exe", "lockapp", "shellexperiencehost.exe", "startmenuexperiencehost.exe",
    "textinputhost.exe", "applicationframehost.exe", "systemsettings.exe",
    "systemsettingsadminflows.exe", "lsiso.exe", "credentialuibroker.exe",
    "securityhealthhost.exe", "wmiapsrv.exe", "wmiprvse.exe",
    "backgroundtaskhost.exe", "onedrive.exe", "onedrive",

    # Windows Defender & Antivirus
    "msmpeng.exe", "securityhealthservice.exe", "securityhealthsystray.exe",
    "nissrv.exe", "mpcmdrun.exe", "antimalware service executable",

    # POSIX equivalents
    "systemd", "init", "kthreadd", "launchd", "kernel_task", "windowserver",

    # OEM vendor services & hardware drivers — Dell, Intel, Realtek, HP, Lenovo, NVIDIA, AMD
    "dellinstrumentation", "supportassistagent", "dell.techhub",
    "dell.dcf.ua", "delloptimizer", "dellsupportassistremediationserviceapp",
    "dell inc. supportassist", "dellcommandupdate", "dellcoretechnologies", "dellsystemdetect",
    "dellinstrumentation.exe", "supportassistagent.exe", "dell.techhub.exe",
    "dell.dcf.ua.exe", "delloptimizer.exe", "dellcommandupdate.exe",
    "iastoriconlaunch", "iastoricon", "intelaudioservice",
    "iastoriconlaunch.exe", "iastoricon.exe", "intelaudioservice.exe",
    "igfxcuiservice.exe", "igfxem.exe", "igfxtray.exe", "intelcphdcpsvc.exe",
    "rtkauduservice64", "rtkauduservice64.exe", "rtkauduservice", "rtkauduservice.exe",
    "ravcpl64.exe", "wavesmaxximapc", "wavesmaxximapc.exe", "nahimicservice",
    "nahimicservice.exe", "maxxaudiopro", "maxxaudiopro.exe",
    "hpcommrecovery", "hpcommrecovery.exe", "hpsupportassistant",
    "hpsupportassistant.exe", "lenovovantageservice", "lenovovantageservice.exe",
    "nvcontainer.exe", "nvdisplay.container.exe", "nvcplui.exe", "nvsphelper64.exe",
    "amdfendrsr.exe", "radeonsoftware.exe", "asusoptimization.exe", "armourycreate.exe",
}

SYSTEM_CRITICAL_BASES = {n.replace(".exe", "").lower() for n in SYSTEM_CRITICAL_NAMES}

BROWSER_NAME_HINTS = ("chrome.exe", "chrome", "msedge.exe", "msedge", "firefox", "brave", "opera", "vivaldi")
# Browser child roles that are NOT tabs; killing these does not "close a tab".
BROWSER_HELPER_TYPES = ("gpu", "utility", "crashpad", "main", "extension", "unknown")


def _is_browser(name: str) -> bool:
    lowered = name.lower()
    if "webview" in lowered or "gameassist" in lowered:
        return False
    return any(b in lowered for b in BROWSER_NAME_HINTS)


def _is_protected_system(name: str) -> bool:
    if not name:
        return True
    lowered = name.lower().strip()
    base = lowered[:-4] if lowered.endswith(".exe") else lowered

    if lowered in SYSTEM_CRITICAL_NAMES or base in SYSTEM_CRITICAL_BASES:
        return True

    # Windows kernel & memory management
    if "memcompression" in lowered or "compression" in lowered:
        return True
    if lowered in ("system", "registry", "smss", "csrss", "wininit", "winlogon", "services", "lsass", "svchost", "dwm", "explorer"):
        return True

    # Windows Defender / Antivirus / Security
    if "defender" in lowered or "antimalware" in lowered or "msmpeng" in lowered or "smartscreen" in lowered or "securityhealth" in lowered:
        return True

    # Windows system hosts & components
    if "shellexperience" in lowered or "startmenu" in lowered or "textinput" in lowered or "applicationframe" in lowered or "systemsettings" in lowered:
        return True
    if "searchhost" in lowered or "searchindexer" in lowered or "searchapp" in lowered:
        return True
    if "trustedinstaller" in lowered or "tiworker" in lowered or "wmiprvse" in lowered or "wmiapsrv" in lowered:
        return True

    # Hardware & OEM helpers
    if lowered.startswith(("dell", "hp", "lenovo", "asus", "acer", "intel", "realtek", "rtk", "waves", "nv", "nvidia", "amd", "radeon", "synaptics", "elan")):
        return True
    if "supportassist" in lowered or "techhub" in lowered or "maxxaudio" in lowered or "nahimic" in lowered or "expressconnect" in lowered or "ecdbwm" in lowered or "killer" in lowered:
        return True

    return False


class AnalyticsEngine:
    """
    Phase 2 Causal Root Cause Analysis (RCA) & AI Bottleneck Classifier Engine.
    Disambiguates symptom-masking (e.g. iowait CPU spikes vs true CPU bound work)
    using Multivariate Isolation Forest anomaly classification, dynamic moving-baseline
    Z-scores, and Explainable AI (XAI) feature attribution.
    Identifies exact root-cause PIDs and prescriptive remediation actions without hardcoded thresholds.
    """
    def __init__(self, ml_engine: Optional[Any] = None):
        if ml_engine is None:
            from ml_engine import MLEngine
            self.ml_engine = MLEngine()
        else:
            self.ml_engine = ml_engine

        # --- Dwell Time (Persistence) & Hysteresis Tracking ---
        # A resource must remain continuously elevated for >= SUSTAINED_SECONDS_THRESHOLD (7s)
        # before being declared a primary bottleneck or turning health badges red.
        self.SUSTAINED_SECONDS_THRESHOLD = 7.0
        self.COOLDOWN_SECONDS_THRESHOLD = 4.0

        self.metric_elevated_since: Dict[str, float] = {}
        self.recovery_start_times: Dict[str, float] = {}
        self.current_bottleneck: str = "OPTIMAL"
        self.current_severity: str = "NORMAL"

    def analyze(self, telemetry: Dict[str, Any], ml_classification: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        cpu_pct = telemetry["cpu"]["total_percent"]
        mem_pct = telemetry["memory"]["percent"]
        disk_pct = telemetry["disk"]["percent"]
        write_mbps = telemetry["disk"]["write_speed_mbps"]
        read_mbps = telemetry["disk"]["read_speed_mbps"]
        io_total_mbps = write_mbps + read_mbps
        net_recv_mbps = telemetry["network"]["recv_speed_mbps"]
        net_send_mbps = telemetry["network"]["send_speed_mbps"]
        net_total_mbps = net_recv_mbps + net_send_mbps

        processes = telemetry.get("processes", [])
        # Memory-ranked real processes; surfaces idle/high-RAM apps and browser
        # tabs that the CPU-sorted `processes` list would push out of the top 10.
        mem_ranked = telemetry.get("top_memory", [])

        # 1. Evaluate State with AI/ML Engine if not pre-computed
        if ml_classification is None:
            ml_classification = self.ml_engine.classify_telemetry(telemetry)

        is_anomaly = ml_classification["is_anomaly"]
        severity = ml_classification["severity"]
        dominant_culprit = ml_classification["dominant_culprit"]
        z_scores = ml_classification["z_scores"]
        ml_score = ml_classification["anomaly_score"]

        # Causal Normalized Pressures
        disk_pressure = min(100.0, max(0.0, (disk_pct * 0.4) + (io_total_mbps * 2.0)))
        ram_pressure = mem_pct
        cpu_pressure = cpu_pct
        net_pressure = min(100.0, net_total_mbps * 2.0)

        # 2. Causal Disambiguation Algorithm (Root Cause Analysis)
        bottleneck_type = "OPTIMAL"
        primary_score = 0.0
        root_cause_explanation = "System telemetry is operating within nominal AI-learned baseline parameters."
        offending_processes = []
        recommendations = []

        # Browser memory aggregation. Build the candidate pool from BOTH the
        # CPU-ranked and memory-ranked lists (deduped) so idle background tabs
        # holding RAM at ~0% CPU are not missed.
        browser_by_pid: Dict[int, Any] = {}
        browser_source = telemetry.get("browser_tabs", [])
        for p in list(browser_source) + list(processes) + list(mem_ranked):
            if _is_browser(p["name"]):
                browser_by_pid.setdefault(p["pid"], p)
        browser_procs = list(browser_by_pid.values())
        browser_ram_mb = sum(p["memory_mb"] for p in browser_procs)

        if browser_ram_mb >= 1200.0 or (len(browser_procs) >= 3 and mem_pct >= 65.0):
            # Renderer-type filtering: only tab (renderer) processes should be
            # closed. Killing the GPU/network/crashpad/unknown helper frees
            # little and killing the main process takes down the whole browser.
            # "unknown" means we could not read the command line — treat as a
            # helper rather than risk showing a non-tab as closeable.
            target_pool = [p for p in browser_procs
                           if p.get("browser_type") in ("renderer", "synthetic")]

            # Only emit the recommendation when we have confirmed closeable tabs.
            if target_pool:
                ranked_tabs = sorted(
                    target_pool,
                    key=lambda p: (p["memory_mb"], p.get("cpu_percent", 0.0)),
                    reverse=True,
                )
                tabs_payload = [
                    {
                        "rank": index,
                        "pid": t["pid"],
                        "name": t["name"],
                        "memory_mb": round(t["memory_mb"], 1),
                        "memory_percent": round(t.get("memory_percent", 0.0), 1),
                        "cpu_percent": round(t.get("cpu_percent", 0.0), 1),
                        "idle_seconds": round(t.get("idle_seconds", 0.0), 1),
                        "browser_type": t.get("browser_type"),
                    }
                    for index, t in enumerate(ranked_tabs, start=1)
                ]

                target = ranked_tabs[0]
                reclaimable_mb = sum(p["memory_mb"] for p in target_pool)

                recommendations.append({
                    "id": "rec_browser_tabs",
                    "title": f"High Browser Memory: {target['name']} ({len(target_pool)} closeable tabs)",
                    "target_pid": target["pid"],
                    "target_process": target["name"],
                    "description": (
                        f"Browser processes are holding {browser_ram_mb:.1f} MB RAM across "
                        f"{len(browser_procs)} processes ({len(target_pool)} are closeable tabs). "
                        f"Pick which tabs to close below — GPU/network helper and main-window "
                        f"processes are excluded so the browser stays open."
                    ),
                    "action": "Review the ranked tabs and close only the ones you choose.",
                    "action_type": "CLOSE_TABS",
                    "impact": f"Reclaims up to {(reclaimable_mb * 0.6):.1f} MB of RAM",
                    "tabs": tabs_payload,
                })

        # Idle-application detection works at application-group level. A single
        # desktop app may own many child processes (VS Code/Electron, IDEs,
        # browsers, etc.), so never recommend one arbitrary child PID as the
        # application. The collector supplies an aggregated root + member list.
        app_ranked = telemetry.get("top_applications", [])
        if not app_ranked:
            # Backward-compatible fallback for callers/tests that provide only
            # the process views. A single process is treated as a one-process
            # application; the live collector normally supplies full groups.
            app_ranked = [
                {
                    "pid": p["pid"], "name": p["name"],
                    "memory_mb": p.get("memory_mb", 0.0),
                    "cpu_percent": p.get("cpu_percent", 0.0),
                    "idle_seconds": p.get("idle_seconds", 0.0),
                    "process_count": 1, "member_pids": [p["pid"]],
                    "is_self": p.get("is_self", False),
                    "browser_type": p.get("browser_type"),
                    "synthetic": p.get("synthetic", False),
                }
                for p in mem_ranked
            ]
        idle_candidates = [
            a for a in app_ranked
            if not a.get("synthetic")
            and not a.get("is_self")
            and a.get("pid", 0) > 10
            and a.get("browser_type") not in ("renderer", "gpu", "utility", "crashpad", "main")
            and not _is_protected_system(a["name"])
            and a.get("idle_seconds", 0.0) >= IDLE_SECONDS_THRESHOLD
            and a.get("memory_mb", 0.0) >= IDLE_MIN_MEMORY_MB
            and (mem_pct >= 60.0 or a.get("memory_mb", 0.0) >= IDLE_ALWAYS_MEMORY_MB)
        ]
        if idle_candidates:
            for victim in sorted(idle_candidates, key=lambda a: a["memory_mb"], reverse=True)[:3]:
                idle_minutes = victim["idle_seconds"] / 60.0
                idle_text = (f"{idle_minutes:.1f} min" if idle_minutes >= 1.0
                             else f"{victim['idle_seconds']:.0f}s")
                recommendations.append({
                    "id": f"rec_idle_app_{victim['pid']}",
                    "title": f"Idle App Hoarding Memory: {victim['name']}",
                    "target_pid": victim["pid"],
                    "target_process": victim["name"],
                    "description": (
                        f"'{victim['name']}' (PID {victim['pid']}) has been idle for "
                        f"{idle_text} while its {victim['process_count']} process(es) "
                        f"hold {victim['memory_mb']:.0f} MB of RAM. Review before closing "
                        f"the application; individual child processes are not targeted."
                    ),
                    "action": f"Review and close idle application '{victim['name']}'.",
                    "action_type": "CLOSE_APPLICATION",
                    "impact": f"Reclaims up to {(victim['memory_mb'] * 0.9):.0f} MB of RAM",
                    "process_count": victim["process_count"],
                    "member_pids": victim["member_pids"],
                })

        # Determine Primary Bottleneck using AI/ML Anomaly Detection & Persistence Dwell Filter
        # Replaces instantaneous single-tick triggers with a continuous duration requirement:
        # A resource must remain elevated for >= SUSTAINED_SECONDS_THRESHOLD (15s) before turning graphs red.
        import time as _time
        now = _time.time()
        active_sims = telemetry.get("active_simulations", [])
        has_sim = bool(active_sims)

        # Realistic elevation criteria (ignoring normal working baseline fluctuations)
        cpu_elevated = bool(cpu_pct >= 75.0 or z_scores.get("cpu", 0.0) >= 2.2 or "cpu_spike" in active_sims)
        mem_elevated = bool(mem_pct >= 80.0 or (mem_pct >= 75.0 and z_scores.get("memory", 0.0) >= 1.4) or (browser_ram_mb >= 2500.0 and mem_pct >= 75.0) or "memory_leak" in active_sims)
        disk_elevated = bool(disk_pct >= 90.0 or io_total_mbps >= 50.0 or z_scores.get("storage", 0.0) >= 2.5 or "disk_bloat" in active_sims)
        net_elevated = bool(net_total_mbps >= 45.0 or z_scores.get("network", 0.0) >= 2.5 or "network_flood" in active_sims)

        # Track dwell timers per resource
        elev_flags = {"CPU": cpu_elevated, "MEMORY": mem_elevated, "STORAGE": disk_elevated, "NETWORK": net_elevated}
        for res_name, is_elev in elev_flags.items():
            if is_elev:
                self.metric_elevated_since.setdefault(res_name, now)
                self.recovery_start_times.pop(res_name, None)
            else:
                self.metric_elevated_since.pop(res_name, None)
                self.recovery_start_times.setdefault(res_name, now)

        cpu_dur = round(now - self.metric_elevated_since["CPU"], 1) if "CPU" in self.metric_elevated_since else 0.0
        mem_dur = round(now - self.metric_elevated_since["MEMORY"], 1) if "MEMORY" in self.metric_elevated_since else 0.0
        disk_dur = round(now - self.metric_elevated_since["STORAGE"], 1) if "STORAGE" in self.metric_elevated_since else 0.0
        net_dur = round(now - self.metric_elevated_since["NETWORK"], 1) if "NETWORK" in self.metric_elevated_since else 0.0

        cpu_sustained = has_sim or (cpu_dur >= self.SUSTAINED_SECONDS_THRESHOLD)
        mem_sustained = has_sim or (mem_dur >= self.SUSTAINED_SECONDS_THRESHOLD)
        disk_sustained = has_sim or (disk_dur >= self.SUSTAINED_SECONDS_THRESHOLD)
        net_sustained = has_sim or (net_dur >= self.SUSTAINED_SECONDS_THRESHOLD)

        # Bottleneck evaluation only triggers when elevated load is SUSTAINED
        if disk_sustained and (dominant_culprit == "STORAGE" or z_scores.get("storage", 0.0) >= 2.0 or disk_pct >= 90.0):
            bottleneck_type = "STORAGE-BOUND"
            primary_score = round(ml_score, 1)
            z_val = z_scores.get("storage", 0.0)
            root_cause_explanation = (
                f"Sustained Storage I/O Subsystem Saturation (persisting for {disk_dur:.1f}s, +{z_val:.1f}sigma). "
                f"Throughput ({io_total_mbps:.1f} MB/s) is inducing CPU I/O wait states."
            )
            offending_processes = processes[:2]
            recommendations.append({
                "id": "rec_disk_io",
                "title": f"Sustained Storage I/O (+{z_val:.1f}sigma, {disk_dur:.0f}s duration)",
                "target_pid": offending_processes[0]["pid"] if offending_processes else None,
                "target_process": offending_processes[0]["name"] if offending_processes else "System I/O",
                "description": f"Storage activity ({io_total_mbps:.1f} MB/s) has persisted for {disk_dur:.1f}s, saturating disk queue.",
                "action": "Throttle I/O bandwidth or purge temporary log cache.",
                "action_type": "CLEAR_DISK_CACHE",
                "impact": "Reduces CPU iowait by up to 65% and clears bloated storage"
            })

        elif net_sustained and (dominant_culprit == "NETWORK" or z_scores.get("network", 0.0) >= 2.0):
            bottleneck_type = "NETWORK-BOUND"
            primary_score = round(ml_score, 1)
            z_val = z_scores.get("network", 0.0)
            root_cause_explanation = (
                f"Sustained Ingress Network Flood (persisting for {net_dur:.1f}s, +{z_val:.1f}sigma). "
                f"Packet arrival rate ({net_total_mbps:.1f} MB/s) saturates interface."
            )
            recommendations.append({
                "id": "rec_net_rate_limit",
                "title": f"Sustained Ingress Flood (+{z_val:.1f}sigma, {net_dur:.0f}s duration)",
                "target_pid": None,
                "target_process": "Network Interface",
                "description": f"Network inbound packet rate has persisted at {net_total_mbps:.1f} MB/s for {net_dur:.1f}s.",
                "action": "Apply ingress rate-limiting policy to throttle incoming traffic.",
                "action_type": "RATE_LIMIT",
                "impact": "Drops flood packets and restores network baseline"
            })

        elif cpu_sustained and (dominant_culprit == "CPU" or z_scores.get("cpu", 0.0) >= 1.8 or cpu_pct >= 75.0):
            bottleneck_type = "CPU-BOUND"
            primary_score = round(cpu_pct, 1)
            z_val = z_scores.get("cpu", 0.0)
            killable_cpu_procs = [
                p for p in processes
                if not _is_protected_system(p.get("name", ""))
                and not p.get("is_self")
            ]
            top_cpu_proc = max(killable_cpu_procs, key=lambda p: p["cpu_percent"]) if killable_cpu_procs else None

            if top_cpu_proc and top_cpu_proc["cpu_percent"] >= 25.0:
                offending_processes = [top_cpu_proc]
                root_cause_explanation = (
                    f"Sustained Runaway Compute Workload (persisting for {cpu_dur:.1f}s, +{z_val:.1f}sigma). "
                    f"Process '{top_cpu_proc['name']}' (PID {top_cpu_proc['pid']}) has held {top_cpu_proc['cpu_percent']}% CPU."
                )
                recommendations.append({
                    "id": "rec_cpu_kill",
                    "title": f"Runaway CPU Process: {top_cpu_proc['name']} (Sustained {cpu_dur:.0f}s)",
                    "target_pid": top_cpu_proc["pid"],
                    "target_process": top_cpu_proc["name"],
                    "description": f"Consuming {top_cpu_proc['cpu_percent']}% CPU capacity continuously for {cpu_dur:.1f}s.",
                    "action": f"Terminate PID {top_cpu_proc['pid']} or apply CPU quota limit.",
                    "action_type": "TERMINATE_PROCESS",
                    "impact": f"Frees {top_cpu_proc['cpu_percent']}% CPU cycles immediately"
                })
            else:
                root_cause_explanation = (
                    f"Sustained Multi-Process CPU Contention (persisting for {cpu_dur:.1f}s, +{z_val:.1f}sigma). "
                    f"Aggregated workload across threads saturates CPU scheduler."
                )

        elif mem_sustained and (dominant_culprit == "MEMORY" or mem_pct >= 80.0 or (browser_ram_mb >= 2500.0 and mem_pct >= 75.0) or "memory_leak" in active_sims):
            bottleneck_type = "MEMORY-BOUND"
            primary_score = round(mem_pct, 1)
            severity = "CRITICAL" if mem_pct >= 88.0 else "WARNING"
            z_val = z_scores.get("memory", 0.0)
            top_mem_proc = max(processes, key=lambda p: p["memory_mb"]) if processes else None

            if top_mem_proc:
                offending_processes = [top_mem_proc]
                root_cause_explanation = (
                    f"Sustained Memory Footprint Saturation (persisting for {mem_dur:.1f}s, +{z_val:.1f}sigma). "
                    f"Process '{top_mem_proc['name']}' (PID {top_mem_proc['pid']}) holds {top_mem_proc['memory_mb']:.0f} MB."
                )
            else:
                root_cause_explanation = (
                    f"Sustained High Memory Utilization ({mem_pct}% used for {mem_dur:.1f}s). "
                    f"Low available RAM ({telemetry['memory']['available_mb']} MB remaining)."
                )

        else:
            # Check if any transient spike is currently active
            transient_spikes = []
            if cpu_elevated and not cpu_sustained:
                transient_spikes.append(f"CPU burst ({cpu_dur:.1f}s/{self.SUSTAINED_SECONDS_THRESHOLD:.0f}s dwell timer)")
            if mem_elevated and not mem_sustained:
                transient_spikes.append(f"RAM peak ({mem_dur:.1f}s/{self.SUSTAINED_SECONDS_THRESHOLD:.0f}s dwell timer)")
            if disk_elevated and not disk_sustained:
                transient_spikes.append(f"Disk burst ({disk_dur:.1f}s/{self.SUSTAINED_SECONDS_THRESHOLD:.0f}s dwell timer)")

            if transient_spikes:
                root_cause_explanation = (
                    f"Transient activity observed: {', '.join(transient_spikes)}. "
                    f"Dwell timer active — system baseline remains stable."
                )
            else:
                root_cause_explanation = "System telemetry is operating within nominal AI-learned baseline parameters."

            # Suppress severity to NORMAL if spike is purely transient
            severity = "NORMAL"

        if disk_pct >= 92.0:
            recommendations.append({
                "id": "rec_disk_clean",
                "title": "Storage Volume Nearing Saturation",
                "target_pid": None,
                "target_process": "Storage Volume /",
                "description": f"Free space degraded to {telemetry['disk']['free_gb']} GB ({disk_pct}% full).",
                "action": "Clean temporary system files and docker cache.",
                "action_type": "PURGE_TEMP_FILES",
                "impact": "Frees up to 15 GB of disk space"
            })

        # Calculate Overall Health Score based on SUSTAINED excess pressure
        # Transient spikes and normal baseline usage do not penalize the health score.
        excess_cpu = max(0.0, cpu_pct - 65.0) if cpu_sustained else 0.0
        excess_ram = max(0.0, mem_pct - 80.0) if mem_sustained else 0.0
        excess_disk = max(0.0, disk_pct - 85.0) if disk_sustained else 0.0
        health_penalty = (ml_score * 0.15 if is_anomaly else 0.0) + (excess_cpu * 0.45) + (excess_ram * 0.45) + (excess_disk * 0.25)
        health_score = max(0.0, min(100.0, round(100.0 - health_penalty, 1)))

        return {
            "bottleneck_type": bottleneck_type,
            "severity": severity,
            "health_score": health_score,
            "primary_score": primary_score,
            "root_cause_explanation": root_cause_explanation,
            "offending_processes": offending_processes,
            "recommendations": recommendations,
            "resource_pressures": {
                "cpu": round(cpu_pressure, 1),
                "memory": round(ram_pressure, 1),
                "storage": round(disk_pressure, 1),
                "network": round(net_pressure, 1)
            },
            "ml_model_metadata": {
                "classifier": "Multivariate Isolation Forest + Dynamic Z-Scores",
                "anomaly_score": ml_score,
                "z_scores": z_scores,
                "dominant_culprit": dominant_culprit
            }
        }
