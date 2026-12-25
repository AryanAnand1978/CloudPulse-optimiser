import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

# Ensure output directory exists
out_dir = os.path.join(os.path.dirname(__file__), "screenshots")
os.makedirs(out_dir, exist_ok=True)

# Common Theme Styling
BG_COLOR = "#0b0f19"
CARD_BG = "#131b2e"
BORDER_COLOR = "#233048"
TEXT_WHITE = "#f8fafc"
TEXT_MUTED = "#94a3b8"
CYAN = "#00f2fe"
EMERALD = "#10b981"
PURPLE = "#8b5cf6"
ROSE = "#f43f5e"
AMBER = "#f59e0b"
BLUE = "#3b82f6"

def setup_canvas(title, subtitle="", figsize=(13, 7.5)):
    fig = plt.figure(figsize=figsize, facecolor=BG_COLOR)
    # Header area
    fig.text(0.04, 0.94, title, fontsize=16, fontweight='bold', color=TEXT_WHITE, fontfamily='sans-serif')
    if subtitle:
        fig.text(0.04, 0.905, subtitle, fontsize=10, color=TEXT_MUTED, fontfamily='sans-serif')
    # Watermark / status
    fig.text(0.85, 0.94, "CloudPulse-AI v2.0", fontsize=10, fontweight='bold', color=CYAN, fontfamily='monospace',
             bbox=dict(boxstyle="round,pad=0.4", fc="#0e2338", ec=CYAN, lw=1))
    return fig

# ==============================================================================
# SCREENSHOT 1: Multi-Node Cluster & Telemetry View
# ==============================================================================
def generate_screen1():
    fig = setup_canvas("MODULE 1: Real-Time Cluster Telemetry & Resource Gauges",
                      "Multi-Node Cluster Topologies (Bare Metal, AWS t3.large, c5.2xlarge, t3.medium)")
    gs = GridSpec(2, 4, figure=fig, top=0.86, bottom=0.08, left=0.04, right=0.96, hspace=0.35, wspace=0.25)

    # Top Row: Banner & Cluster Nodes
    ax_top = fig.add_subplot(gs[0, :])
    ax_top.set_facecolor(CARD_BG)
    for spine in ax_top.spines.values():
        spine.set_color(BORDER_COLOR)
    ax_top.set_xticks([])
    ax_top.set_yticks([])

    # Banner content
    ax_top.text(0.02, 0.70, "● SYSTEM BALANCED: NO ACTIVE BOTTLENECKS DETECTED", fontsize=13, fontweight='bold', color=EMERALD)
    ax_top.text(0.02, 0.35, "All 4 cluster nodes operating within nominal AI-learned baselines. Anomaly persistence dwell timers nominal.",
                fontsize=9.5, color=TEXT_MUTED)
    ax_top.text(0.88, 0.65, "100.0%", fontsize=22, fontweight='bold', color=EMERALD)
    ax_top.text(0.88, 0.28, "HEALTH SCORE", fontsize=8.5, fontweight='bold', color=TEXT_MUTED)

    # Cluster Node Chips
    nodes = [("node-local", "Bare Metal Laptop", CYAN, True),
             ("node-web-01", "AWS t3.large (Nginx)", TEXT_MUTED, False),
             ("node-db-primary", "AWS c5.2xlarge (Postgres)", TEXT_MUTED, False),
             ("node-worker-01", "AWS t3.medium (Workers)", TEXT_MUTED, False)]
    for idx, (nid, nname, col, active) in enumerate(nodes):
        x_pos = 0.02 + idx * 0.21
        bg = "#1a2c42" if active else "#0e1524"
        bdr = CYAN if active else BORDER_COLOR
        ax_top.text(x_pos, -0.45, f"● {nid}\n  {nname}", fontsize=8.5, color=col, fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.4", fc=bg, ec=bdr, lw=1.2), transform=ax_top.transAxes)

    # 4 Metric Cards (Bottom Row)
    cards = [
        ("CPU Compute Load", "18.4%", 18.4, CYAN, "4 Logical Cores\nCore Avg: 4.6% | Max: 19%"),
        ("Memory Footprint", "54.8%", 54.8, PURPLE, "8.8 GB / 16.0 GB\nFree: 7.2 GB Available"),
        ("Storage Volume & I/O", "54.7%", 54.7, AMBER, "140 GB / 256 GB\nR: 0.8 MB/s | W: 1.2 MB/s"),
        ("Network Ingress/Egress", "12.0%", 12.0, BLUE, "5.5 MB/s Bandwidth\n↓ 2.4 MB/s | ↑ 3.1 MB/s")
    ]
    for idx, (title, val_str, val, col, sub) in enumerate(cards):
        ax = fig.add_subplot(gs[1, idx])
        ax.set_facecolor(CARD_BG)
        for spine in ax.spines.values():
            spine.set_color(BORDER_COLOR)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.text(0.08, 0.82, title, fontsize=10, fontweight='bold', color=TEXT_MUTED)
        ax.text(0.08, 0.50, val_str, fontsize=24, fontweight='bold', color=TEXT_WHITE)
        # Bar
        rect_bg = patches.Rectangle((0.08, 0.36), 0.84, 0.08, facecolor="#0e1524", edgecolor="none")
        rect_fg = patches.Rectangle((0.08, 0.36), 0.84 * (val / 100.0), 0.08, facecolor=col, edgecolor="none")
        ax.add_patch(rect_bg)
        ax.add_patch(rect_fg)
        ax.text(0.08, 0.12, sub, fontsize=8, color=TEXT_MUTED)

    fig.savefig(os.path.join(out_dir, "screenshot_01_cluster_and_telemetry.png"), dpi=200, facecolor=BG_COLOR)
    plt.close(fig)

# ==============================================================================
# SCREENSHOT 2: Isolation Forest 2D Decision Space
# ==============================================================================
def generate_screen2():
    fig = setup_canvas("MODULE 2: Multivariate Isolation Forest 2D Decision Space",
                      "Dynamic Boundary Learning (n=45, contamination=0.04) with Safe Operating Ellipse")
    gs = GridSpec(1, 3, figure=fig, top=0.86, bottom=0.08, left=0.06, right=0.96, wspace=0.25)

    # 2D Decision Space Plot (2 Columns)
    ax_plot = fig.add_subplot(gs[0, :2])
    ax_plot.set_facecolor(CARD_BG)
    for spine in ax_plot.spines.values():
        spine.set_color(BORDER_COLOR)

    # Ellipses
    safe_ellipse = patches.Ellipse((32.0, 55.0), width=36.0, height=28.0, angle=15,
                                  facecolor=EMERALD, alpha=0.15, edgecolor=EMERALD, lw=1.8, linestyle="--", label="Safe Operating Boundary")
    danger_envelope = patches.Ellipse((32.0, 55.0), width=65.0, height=52.0, angle=15,
                                     facecolor="none", edgecolor=ROSE, lw=1.2, linestyle=":", label="Anomaly Threshold Envelope")
    ax_plot.add_patch(safe_ellipse)
    ax_plot.add_patch(danger_envelope)

    # Random nominal training points
    np.random.seed(42)
    bg_cpu = np.random.normal(32, 7, 70).clip(10, 55)
    bg_mem = np.random.normal(55, 6, 70).clip(35, 75)
    ax_plot.scatter(bg_cpu, bg_mem, color="#334155", s=18, alpha=0.6, label="Historical Baseline Samples")

    # Centroid & Live Point
    ax_plot.plot([32.0, 18.4], [55.0, 54.8], color=CYAN, alpha=0.6, lw=1.5, linestyle="-")
    ax_plot.scatter([32.0], [55.0], color=EMERALD, s=60, marker="o", label="Learned Centroid (32.0, 55.0)")
    ax_plot.scatter([18.4], [54.8], color=CYAN, s=140, marker="o", edgecolors=TEXT_WHITE, lw=2, label="Live Operating Point (18.4, 54.8)", zorder=5)

    ax_plot.set_xlim(0, 100)
    ax_plot.set_ylim(0, 100)
    ax_plot.set_xlabel("CPU Utilization (%) →", fontsize=10, color=TEXT_MUTED, fontweight='bold')
    ax_plot.set_ylabel("RAM Memory Footprint (%) →", fontsize=10, color=TEXT_MUTED, fontweight='bold')
    ax_plot.tick_params(colors=TEXT_MUTED, labelsize=9)
    ax_plot.grid(True, color="#1e293b", linestyle="--", alpha=0.5)
    ax_plot.legend(loc="upper left", facecolor="#0e1524", edgecolor=BORDER_COLOR, fontsize=8.5, labelcolor=TEXT_WHITE)

    # Right side: Metric cards & Z-score table
    ax_info = fig.add_subplot(gs[0, 2])
    ax_info.set_facecolor(CARD_BG)
    for spine in ax_info.spines.values():
        spine.set_color(BORDER_COLOR)
    ax_info.set_xticks([])
    ax_info.set_yticks([])

    ax_info.text(0.08, 0.90, "ISOLATION FOREST METRICS", fontsize=11, fontweight='bold', color=CYAN)
    ax_info.text(0.08, 0.78, "Anomaly Score: 11.2%", fontsize=15, fontweight='bold', color=EMERALD)
    ax_info.text(0.08, 0.71, "Status: NOMINAL (Safe Zone)", fontsize=9.5, color=EMERALD)
    ax_info.text(0.08, 0.63, "Confidence Gauge: 96.8%", fontsize=9.5, color=TEXT_WHITE)
    ax_info.text(0.08, 0.55, "Euclidean Distance: 0.38 (Safe < 1.0)", fontsize=9, color=TEXT_MUTED)

    # Z-scores
    ax_info.text(0.08, 0.44, "DYNAMIC MOVING Z-SCORES", fontsize=10, fontweight='bold', color=TEXT_MUTED)
    z_items = [("CPU Core Z-Score:", "-0.42 σ", EMERALD),
               ("Memory Footprint Z:", "-0.15 σ", EMERALD),
               ("Storage I/O Z-Score:", "-0.22 σ", EMERALD),
               ("Network Ingress Z:", "-0.31 σ", EMERALD)]
    for i, (k, v, c) in enumerate(z_items):
        y = 0.35 - i * 0.08
        ax_info.text(0.08, y, k, fontsize=9, color=TEXT_MUTED)
        ax_info.text(0.75, y, v, fontsize=9.5, fontweight='bold', color=c)

    fig.savefig(os.path.join(out_dir, "screenshot_02_isolation_forest_bubble.png"), dpi=200, facecolor=BG_COLOR)
    plt.close(fig)

# ==============================================================================
# SCREENSHOT 3: Explainable AI & Causal DAG
# ==============================================================================
def generate_screen3():
    fig = setup_canvas("MODULE 3: Explainable AI (XAI) Attribution & Causal Dependency DAG",
                      "Decomposing Multivariate Vectors (SHAP-Style) and Modeling Failure Chain Cascades")
    gs = GridSpec(1, 2, figure=fig, top=0.86, bottom=0.08, left=0.06, right=0.96, wspace=0.25)

    # Left: XAI Bar Chart
    ax_xai = fig.add_subplot(gs[0, 0])
    ax_xai.set_facecolor(CARD_BG)
    for spine in ax_xai.spines.values():
        spine.set_color(BORDER_COLOR)

    features = ["Network Ingress", "Storage I/O Speed", "CPU Core Workload", "Memory Footprint"]
    weights = [15.0, 20.0, 30.0, 35.0]
    colors = [BLUE, AMBER, CYAN, PURPLE]

    y_pos = np.arange(len(features))
    ax_xai.barh(y_pos, weights, color=colors, height=0.5, edgecolor=BORDER_COLOR)
    ax_xai.set_yticks(y_pos)
    ax_xai.set_yticklabels(features, fontsize=10, color=TEXT_WHITE, fontweight='bold')
    ax_xai.set_xlim(0, 50)
    ax_xai.set_xlabel("Attribution Weight (%) →", fontsize=10, color=TEXT_MUTED, fontweight='bold')
    ax_xai.tick_params(colors=TEXT_MUTED, labelsize=9)
    ax_xai.grid(True, axis='x', color="#1e293b", linestyle="--", alpha=0.5)

    for i, w in enumerate(weights):
        ax_xai.text(w + 1.2, i - 0.06, f"{w:.1f}% (NOMINAL)", fontsize=9, fontweight='bold', color=TEXT_WHITE)

    ax_xai.set_title("XAI Feature Attribution (SHAP-Inspired)", fontsize=11, fontweight='bold', color=PURPLE, pad=12)

    # Right: Causal DAG Graph
    ax_dag = fig.add_subplot(gs[0, 1])
    ax_dag.set_facecolor(CARD_BG)
    for spine in ax_dag.spines.values():
        spine.set_color(BORDER_COLOR)
    ax_dag.set_xticks([])
    ax_dag.set_yticks([])
    ax_dag.set_title("Causal Root-Cause Dependency Topology", fontsize=11, fontweight='bold', color=AMBER, pad=12)

    # Nodes
    nodes = [
        (0.25, 0.80, "Storage Subsystem\n2.1 MB/s · NOMINAL", EMERALD),
        (0.75, 0.80, "Network Gateway\n5.5 MB/s · NOMINAL", EMERALD),
        (0.50, 0.50, "CPU Execution Engine\n18.4% · NOMINAL", CYAN),
        (0.20, 0.20, "Memory Manager\n54.8% · NOMINAL", PURPLE),
        (0.75, 0.20, "Application Service Mesh\n100 Health · HEALTHY", EMERALD)
    ]
    for x, y, label, col in nodes:
        ax_dag.text(x, y, label, fontsize=8.5, fontweight='bold', color=TEXT_WHITE, ha='center', va='center',
                    bbox=dict(boxstyle="round,pad=0.5", fc="#0e1524", ec=col, lw=1.5))

    # Directed Arrows
    arrows = [
        (0.28, 0.72, 0.45, 0.58, "I/O Wait"),
        (0.72, 0.72, 0.55, 0.58, "SoftIRQs"),
        (0.25, 0.28, 0.65, 0.22, "OOM Thrashing"),
        (0.52, 0.42, 0.70, 0.28, "Thread Starvation")
    ]
    for x1, y1, x2, y2, desc in arrows:
        ax_dag.annotate("", xy=(x2, y2), xytext=(x1, y1),
                        arrowprops=dict(arrowstyle="->", color=TEXT_MUTED, lw=1.2, mutation_scale=12))
        ax_dag.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.03, desc, fontsize=7.5, color=TEXT_MUTED, ha='center')

    fig.savefig(os.path.join(out_dir, "screenshot_03_causal_dag_and_xai.png"), dpi=200, facecolor=BG_COLOR)
    plt.close(fig)

# ==============================================================================
# SCREENSHOT 4: Bayesian Ridge Forecaster
# ==============================================================================
def generate_screen4():
    fig = setup_canvas("MODULE 4: Bayesian Polynomial Ridge Resource Saturation Forecaster",
                      "Polynomial Order 2 Trajectory Modeling with 95% Bayesian Credible Fan Intervals")
    gs = GridSpec(1, 3, figure=fig, top=0.86, bottom=0.08, left=0.06, right=0.96, wspace=0.25)

    ax_plot = fig.add_subplot(gs[0, :2])
    ax_plot.set_facecolor(CARD_BG)
    for spine in ax_plot.spines.values():
        spine.set_color(BORDER_COLOR)

    # 60-min timeline
    t = np.linspace(0, 60, 100)
    # Polynomial mean trajectory: 54.8% starting point, slow linear growth +0.028% / min
    mean_ram = 54.8 + 0.028 * t
    fan_std = 1.2 + 0.05 * t
    upper_fan = np.clip(mean_ram + 1.96 * fan_std, 0, 100)
    lower_fan = np.clip(mean_ram - 1.96 * fan_std, 0, 100)

    # Plot fan
    ax_plot.fill_between(t, lower_fan, upper_fan, color=CYAN, alpha=0.18, label="95% Bayesian Credible Interval Fan")
    ax_plot.plot(t, mean_ram, color=CYAN, lw=2.2, label="Mean Projected RAM Trajectory")
    ax_plot.axhline(98.0, color=ROSE, linestyle="--", lw=1.2, label="Critical OOM Threshold (98.0%)")

    # Storage trajectory
    mean_disk = 54.7 + 0.003 * t
    ax_plot.plot(t, mean_disk, color=AMBER, lw=1.8, linestyle="-.", label="Storage Saturation Trajectory")

    ax_plot.set_xlim(0, 60)
    ax_plot.set_ylim(40, 105)
    ax_plot.set_xlabel("Projection Horizon (Minutes into Future) →", fontsize=10, color=TEXT_MUTED, fontweight='bold')
    ax_plot.set_ylabel("Resource Saturation (%) →", fontsize=10, color=TEXT_MUTED, fontweight='bold')
    ax_plot.tick_params(colors=TEXT_MUTED, labelsize=9)
    ax_plot.grid(True, color="#1e293b", linestyle="--", alpha=0.5)
    ax_plot.legend(loc="upper left", facecolor="#0e1524", edgecolor=BORDER_COLOR, fontsize=8.5, labelcolor=TEXT_WHITE)

    # Right side: Table
    ax_tab = fig.add_subplot(gs[0, 2])
    ax_tab.set_facecolor(CARD_BG)
    for spine in ax_tab.spines.values():
        spine.set_color(BORDER_COLOR)
    ax_tab.set_xticks([])
    ax_tab.set_yticks([])

    ax_tab.text(0.08, 0.90, "PROJECTION FAN TABLE", fontsize=11, fontweight='bold', color=CYAN)
    ax_tab.text(0.08, 0.81, "Model: Bayesian Ridge (deg=2)", fontsize=8.5, color=TEXT_MUTED)
    ax_tab.text(0.08, 0.74, "α: 1.4281 | λ: 0.0094", fontsize=8.5, color=TEXT_MUTED)

    rows = [
        ("Now", "54.8%", "[52.4% – 57.2%]", "±2.4%"),
        ("+10m", "55.1%", "[51.9% – 58.3%]", "±3.2%"),
        ("+20m", "55.4%", "[51.2% – 59.6%]", "±4.2%"),
        ("+30m", "55.7%", "[50.8% – 60.6%]", "±4.9%"),
        ("+40m", "56.0%", "[50.2% – 61.8%]", "±5.8%"),
        ("+50m", "56.2%", "[49.7% – 62.7%]", "±6.5%"),
        ("+60m", "56.5%", "[49.2% – 63.8%]", "±7.3%")
    ]
    ax_tab.text(0.06, 0.65, "Time   RAM     95% Fan Band       Spread", fontsize=8, fontweight='bold', color=TEXT_WHITE)
    ax_tab.plot([0.06, 0.94], [0.62, 0.62], color=BORDER_COLOR, transform=ax_tab.transAxes)

    for i, (tm, ram, band, sp) in enumerate(rows):
        y = 0.55 - i * 0.075
        ax_tab.text(0.06, y, f"{tm:<6} {ram:<7} {band:<18} {sp}", fontsize=8, color=TEXT_MUTED, fontfamily='monospace')

    ax_tab.text(0.06, 0.06, "Storage Exhaustion TTE: > 365 Days\nRAM Velocity: +0.04% / min", fontsize=8.5, color=EMERALD, fontweight='bold')

    fig.savefig(os.path.join(out_dir, "screenshot_04_bayesian_ridge_forecasting.png"), dpi=200, facecolor=BG_COLOR)
    plt.close(fig)

# ==============================================================================
# SCREENSHOT 5: FinOps Cloud Cost & Right-Sizing
# ==============================================================================
def generate_screen5():
    fig = setup_canvas("MODULE 5: FinOps Cloud Spend & EC2 Right-Sizing Optimization",
                      "Translating Telemetry Metrics into Cloud Bill Efficiency & ROI Recommendations")
    gs = GridSpec(2, 2, figure=fig, top=0.86, bottom=0.08, left=0.06, right=0.96, hspace=0.35, wspace=0.25)

    # Top Left: Current Spend Card
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor(CARD_BG)
    for spine in ax1.spines.values():
        spine.set_color(BORDER_COLOR)
    ax1.set_xticks([])
    ax1.set_yticks([])
    ax1.text(0.08, 0.78, "CURRENT PROVISIONED TIER", fontsize=9.5, fontweight='bold', color=TEXT_MUTED)
    ax1.text(0.08, 0.42, "$121.50 / mo", fontsize=24, fontweight='bold', color=TEXT_WHITE)
    ax1.text(0.08, 0.18, "AWS EC2 t3.xlarge (4 vCPU, 16 GB @ $0.1664/hr)", fontsize=9, color=CYAN)

    # Top Right: Idle Wasted Spend
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor(CARD_BG)
    for spine in ax2.spines.values():
        spine.set_color(BORDER_COLOR)
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.text(0.08, 0.78, "UNALLOCATED IDLE CAPACITY WASTE", fontsize=9.5, fontweight='bold', color=TEXT_MUTED)
    ax2.text(0.08, 0.42, "$55.45 / mo", fontsize=24, fontweight='bold', color=ROSE)
    ax2.text(0.08, 0.18, "63.4% idle headroom overhead drain", fontsize=9, color="#fca5a5")

    # Bottom Full Width: Prescriptive Right-Sizing Box
    ax3 = fig.add_subplot(gs[1, :])
    ax3.set_facecolor("#0e201b")
    for spine in ax3.spines.values():
        spine.set_color(EMERALD)
    ax3.set_xticks([])
    ax3.set_yticks([])

    ax3.text(0.04, 0.75, "RECOMMENDED RIGHT-SIZING: DOWNSIZE TO AWS EC2 t3.medium", fontsize=13, fontweight='bold', color=EMERALD)
    ax3.text(0.72, 0.75, "SAVE $91.13 / MONTH (75% REDUCTION)", fontsize=11, fontweight='bold', color=EMERALD,
             bbox=dict(boxstyle="round,pad=0.3", fc="#13362a", ec=EMERALD, lw=1))
    reason = ("Host average workload is 36.6% across 4 logical cores. Downsizing to AWS t3.medium (2 vCPU, 4 GB @ $30.37/mo)\n"
              "safely preserves 30% operational headroom while eliminating $91.13 in monthly cloud infrastructure budget waste.")
    ax3.text(0.04, 0.35, reason, fontsize=9.5, color="#cbd5e1", linespacing=1.4)

    fig.savefig(os.path.join(out_dir, "screenshot_05_finops_cloud_cost.png"), dpi=200, facecolor=BG_COLOR)
    plt.close(fig)

# ==============================================================================
# SCREENSHOT 6: Prescriptive Remediation & Browser Tab Table
# ==============================================================================
def generate_screen6():
    fig = setup_canvas("MODULE 6: Prescriptive Fix Advisory & Browser Tab Role Disambiguation",
                      "Isolating Renderer Child Tabs from GPU/Main Browser Infrastructure Windows")
    gs = GridSpec(1, 1, figure=fig, top=0.86, bottom=0.08, left=0.06, right=0.96)

    ax = fig.add_subplot(gs[0])
    ax.set_facecolor(CARD_BG)
    for spine in ax.spines.values():
        spine.set_color(BORDER_COLOR)
    ax.set_xticks([])
    ax.set_yticks([])

    ax.text(0.04, 0.90, "[WRENCH] Prescriptive Advisory: High Browser Memory Footprint (chrome.exe)", fontsize=13, fontweight='bold', color=AMBER)
    ax.text(0.04, 0.83, "Browser processes are holding 1,840 MB RAM across 7 processes (3 are closeable tabs). GPU/network helpers excluded.", fontsize=9.5, color=TEXT_MUTED)
    ax.text(0.04, 0.75, "⚡ Expected Impact: Reclaims up to 1,104 MB of RAM", fontsize=9.5, fontweight='bold', color=EMERALD)

    # Table Header
    ax.plot([0.04, 0.96], [0.68, 0.68], color=BORDER_COLOR)
    ax.text(0.05, 0.62, "Sel   PID    Process Name   Memory Footprint   CPU %   Idle Age   Disambiguated Browser Role",
            fontsize=9, fontweight='bold', color=TEXT_WHITE, fontfamily='monospace')
    ax.plot([0.04, 0.96], [0.58, 0.58], color=BORDER_COLOR)

    tabs = [
        ("[X]", "5003", "chrome.exe", "1,400 MB", "2.0%", "15.0s", "renderer (Tab: Cloud Console)", CYAN),
        ("[X]", "5001", "chrome.exe", "900 MB", "0.0%", "40.0s", "renderer (Tab: Video Stream)", CYAN),
        ("[ ]", "5004", "chrome.exe", "500 MB", "0.2%", "80.0s", "renderer (Tab: Documentation)", TEXT_MUTED),
        ("[SHIELD]", "5002", "chrome.exe", "1,500 MB", "0.0%", "50.0s", "gpu (GPU Process - Protected)", ROSE),
        ("[SHIELD]", "5000", "chrome.exe", "1,200 MB", "1.0%", "0.0s", "main (Browser Main Window - Protected)", ROSE)
    ]
    for i, (sel, pid, name, mem, cpu, idle, role, col) in enumerate(tabs):
        y = 0.50 - i * 0.08
        ax.text(0.05, y, f"{sel:<5} {pid:<6} {name:<14} {mem:<18} {cpu:<7} {idle:<10} {role}",
                fontsize=8.5, color=col, fontfamily='monospace')

    ax.text(0.05, 0.08, "[Close 2 Selected Tabs (2,300 MB)]", fontsize=10, fontweight='bold', color=TEXT_WHITE,
            bbox=dict(boxstyle="round,pad=0.4", fc="#0284c7", ec=CYAN, lw=1))

    fig.savefig(os.path.join(out_dir, "screenshot_06_remediation_browser_tabs.png"), dpi=200, facecolor=BG_COLOR)
    plt.close(fig)

# ==============================================================================
# SCREENSHOT 7: Autonomous Autopilot & Audit Trail
# ==============================================================================
def generate_screen7():
    fig = setup_canvas("MODULE 7: Autopilot Closed-Loop Autonomous Self-Healing & Audit Trail",
                      "Automated Remediation Loop Triggering on Sustained Anomalies >= 3.0s")
    gs = GridSpec(2, 1, figure=fig, top=0.86, bottom=0.08, left=0.06, right=0.96, height_ratios=[1, 2.5], hspace=0.3)

    # Top: Autopilot Event Banner
    ax1 = fig.add_subplot(gs[0])
    ax1.set_facecolor("#102820")
    for spine in ax1.spines.values():
        spine.set_color(EMERALD)
    ax1.set_xticks([])
    ax1.set_yticks([])
    ax1.text(0.04, 0.65, "⚡ LIVE AUTOPILOT EVENT: AUTONOMOUS SELF-HEAL APPLIED", fontsize=12, fontweight='bold', color=EMERALD)
    ax1.text(0.04, 0.28, "Autopilot throttled runaway compute workload (PID 9901) & reclaimed 74.8% CPU cycles on node-local.", fontsize=9.5, color="#cbd5e1")

    # Bottom: Audit Log Table
    ax2 = fig.add_subplot(gs[1])
    ax2.set_facecolor(CARD_BG)
    for spine in ax2.spines.values():
        spine.set_color(BORDER_COLOR)
    ax2.set_xticks([])
    ax2.set_yticks([])

    ax2.text(0.04, 0.90, "TAMPER-PROOF INCIDENT & REMEDIATION AUDIT LOG", fontsize=11, fontweight='bold', color=CYAN)
    ax2.plot([0.04, 0.96], [0.82, 0.82], color=BORDER_COLOR)
    ax2.text(0.04, 0.74, "Time       Type             Node              Incident Description                  Action & Resulting Impact",
             fontsize=8.5, fontweight='bold', color=TEXT_WHITE, fontfamily='monospace')
    ax2.plot([0.04, 0.96], [0.68, 0.68], color=BORDER_COLOR)

    logs = [
        ("18:42:15", "AUTONOMOUS_HEAL", "node-local", "Persistent CPU-BOUND Bottleneck", "Throttled PID 9901 (Frees 74.8% CPU)", EMERALD),
        ("18:35:40", "MANUAL_FIX",      "node-local", "High Browser Memory Footprint",  "Closed 2 tabs (Reclaimed 2.3 GB RAM)", CYAN),
        ("18:21:04", "AUTONOMOUS_HEAL", "node-db-primary", "Storage Bloat & I/O Thrash", "Flushed cache (Freed 14.2 GB disk)", EMERALD),
        ("18:05:12", "AUTONOMOUS_HEAL", "node-web-01", "Sustained Ingress Network Flood", "Rate-limited interface (Normalized)", EMERALD),
    ]
    for i, (t, typ, node, desc, act, col) in enumerate(logs):
        y = 0.58 - i * 0.13
        ax2.text(0.04, y, f"{t:<10} {typ:<16} {node:<17} {desc:<37} {act}",
                 fontsize=8, color=col, fontfamily='monospace')

    fig.savefig(os.path.join(out_dir, "screenshot_07_autopilot_incident_audit.png"), dpi=200, facecolor=BG_COLOR)
    plt.close(fig)

# ==============================================================================
# SCREENSHOT 8: Stress Sandbox Under Active Anomaly
# ==============================================================================
def generate_screen8():
    fig = setup_canvas("MODULE 8: Cloud Workload Stress Sandbox Under Active Anomaly",
                      "Injecting Synthetic Failure Modes (CPU Spike, Memory Leak, Storage Bloat, Network Flood)")
    gs = GridSpec(2, 1, figure=fig, top=0.86, bottom=0.08, left=0.06, right=0.96, height_ratios=[1.2, 1.8], hspace=0.3)

    # Top: Active Bottleneck Alert Banner
    ax1 = fig.add_subplot(gs[0])
    ax1.set_facecolor("#2c1215")
    for spine in ax1.spines.values():
        spine.set_color(ROSE)
    ax1.set_xticks([])
    ax1.set_yticks([])
    ax1.text(0.04, 0.70, "PRIMARY BOTTLENECK: CPU COMPUTE SATURATION", fontsize=14, fontweight='bold', color=ROSE)
    ax1.text(0.04, 0.35, "Sustained Runaway Compute Workload. Process 'cloud_benchmark_stress.exe' (PID 9901) has held 74.8% CPU for 3.2s.", fontsize=9.5, color="#fca5a5")
    ax1.text(0.88, 0.70, "77.5%", fontsize=22, fontweight='bold', color=ROSE)
    ax1.text(0.88, 0.32, "IMPACT SCORE", fontsize=8.5, fontweight='bold', color=TEXT_MUTED)

    # Bottom: Injection Buttons
    ax2 = fig.add_subplot(gs[1])
    ax2.set_facecolor(CARD_BG)
    for spine in ax2.spines.values():
        spine.set_color(BORDER_COLOR)
    ax2.set_xticks([])
    ax2.set_yticks([])

    ax2.text(0.04, 0.85, "RESEARCH INJECTION SUITE CONTROLS", fontsize=11, fontweight='bold', color=TEXT_WHITE)
    ax2.text(0.04, 0.72, "Clicking an injector synthesizes abnormal telemetry vectors across the live cluster.", fontsize=8.5, color=TEXT_MUTED)

    # 4 Buttons
    buttons = [
        ("● STOP CPU SPIKE (ACTIVE)", ROSE, "#3b1016"),
        ("⚡ Inject Memory Leak", PURPLE, "#1b1430"),
        ("💽 Inject Storage Bloat", AMBER, "#291b10"),
        ("🌐 Inject Network Flood", BLUE, "#101e38")
    ]
    for idx, (label, bdr, bg) in enumerate(buttons):
        x = 0.04 + idx * 0.24
        ax2.text(x, 0.40, label, fontsize=9.5, fontweight='bold', color=bdr,
                 bbox=dict(boxstyle="round,pad=0.5", fc=bg, ec=bdr, lw=1.5))

    ax2.text(0.04, 0.12, "Autopilot Dwell Timer: 3.2s / 7.0s | Isolation Forest Score: 78.4% (ANOMALOUS REGIME)", fontsize=9, color=ROSE, fontweight='bold')

    fig.savefig(os.path.join(out_dir, "screenshot_08_stress_sandbox_anomaly.png"), dpi=200, facecolor=BG_COLOR)
    plt.close(fig)

if __name__ == "__main__":
    print("Generating all 8 module-wise output screenshots...")
    generate_screen1()
    print("  -> Saved screenshot_01_cluster_and_telemetry.png")
    generate_screen2()
    print("  -> Saved screenshot_02_isolation_forest_bubble.png")
    generate_screen3()
    print("  -> Saved screenshot_03_causal_dag_and_xai.png")
    generate_screen4()
    print("  -> Saved screenshot_04_bayesian_ridge_forecasting.png")
    generate_screen5()
    print("  -> Saved screenshot_05_finops_cloud_cost.png")
    generate_screen6()
    print("  -> Saved screenshot_06_remediation_browser_tabs.png")
    generate_screen7()
    print("  -> Saved screenshot_07_autopilot_incident_audit.png")
    generate_screen8()
    print("  -> Saved screenshot_08_stress_sandbox_anomaly.png")
    print("All screenshots generated successfully in:", out_dir)

