import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCREENSHOTS_DIR = os.path.join(BASE_DIR, "screenshots")
PDF_OUTPUT_PATH = os.path.join(BASE_DIR, "PROJECT_REPORT.pdf")

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(36, 762, "CloudPulse-AI (Phase 2): Autonomous Cloud Performance Optimizer Report")
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.5)
            self.line(36, 756, 576, 756)
        # Footer
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(576, 24, page_str)
        self.drawString(36, 24, "CONFIDENTIAL & PROPRIETARY — ADVANCED SRE RESEARCH LAB")
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(36, 34, 576, 34)
        self.restoreState()

def build_pdf():
    print("[PDF] Building publication-grade PDF report...")
    doc = SimpleDocTemplate(
        PDF_OUTPUT_PATH,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    # Custom typography styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#0284c7"),
        spaceAfter=12
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#0f172a"),
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#0369a1"),
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12.5,
        textColor=colors.HexColor("#334155"),
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'DocBullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#334155"),
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=3
    )

    code_style = ParagraphStyle(
        'DocCode',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#0f172a")
    )

    story = []

    # Title Area
    story.append(Paragraph("CloudPulse-AI (Phase 2): Autonomous Cloud Optimizer", title_style))
    story.append(Paragraph("<b>System Engineering & Research Project Report</b> • Multi-Node Telemetry, Multivariate Isolation Forest, Causal RCA, Bayesian Forecaster & Autopilot Healing", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0284c7"), spaceBefore=0, spaceAfter=10))

    # Executive Summary Table
    meta_data = [
        [Paragraph("<b>Parameter</b>", body_style), Paragraph("<b>Engineering Specification</b>", body_style)],
        [Paragraph("<b>Project Domain</b>", body_style), Paragraph("Autonomous Site Reliability Engineering (SRE), Causal AI, FinOps", body_style)],
        [Paragraph("<b>Core Architecture</b>", body_style), Paragraph("Decoupled Microservices: FastAPI REST Server + React 19 Client", body_style)],
        [Paragraph("<b>AI / ML Algorithms</b>", body_style), Paragraph("Isolation Forest (n=45), Bayesian Polynomial Ridge, EMA (α=0.22), DAG Cascades", body_style)],
        [Paragraph("<b>Autonomous Loop</b>", body_style), Paragraph("Closed-Loop Autopilot with 3.0s Hysteresis & Tamper-Proof Audit Trail", body_style)],
        [Paragraph("<b>Safety Mechanisms</b>", body_style), Paragraph("NT Kernel & POSIX Critical Process Shields, Browser Role Disambiguation", body_style)],
    ]
    meta_table = Table(meta_data, colWidths=[140, 400])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (1, 0), colors.HexColor("#e0f2fe")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    def add_screenshot_block(img_filename, caption, width=540, height=220):
        img_path = os.path.join(SCREENSHOTS_DIR, img_filename)
        # Fallback to screenshot_*.png if live_*.png not available
        if not os.path.exists(img_path):
            alt_name = img_filename.replace("live_", "screenshot_").replace("nominal_dashboard", "01_cluster_and_telemetry").replace("ml_studio_causal", "02_isolation_forest_bubble").replace("forecaster_finops", "04_bayesian_ridge_forecasting").replace("process_table_idle", "06_remediation_browser_tabs").replace("cpu_spike_anomaly", "08_stress_sandbox_anomaly").replace("autopilot_self_healed", "07_autopilot_incident_audit")
            img_path = os.path.join(SCREENSHOTS_DIR, alt_name)
        
        if os.path.exists(img_path):
            story.append(RLImage(img_path, width=width, height=height))
            story.append(Spacer(1, 3))
            story.append(Paragraph(f"<i>Figure: {caption}</i>", ParagraphStyle('Cap', fontName='Helvetica-Oblique', fontSize=7.5, textColor=colors.HexColor("#64748b"), alignment=1)))
            story.append(Spacer(1, 8))

    # MODULE 1
    story.append(Paragraph("1. Module 1: Cluster Telemetry & Real-Time Resource Gauges", h1_style))
    story.append(Paragraph("Ingests per-core CPU, memory RSS, disk read/write throughput, and network ingress/egress across heterogeneous cluster nodes (Bare Metal Workstation, AWS Nginx Web Tier, PostgreSQL Database, and Async Worker Pool). Tracks parent-child application groups and monitors idle process ages.", body_style))
    add_screenshot_block("live_01_nominal_dashboard.png", "Live Cluster Telemetry Dashboard (Nominal Operating State, 100% Health)", width=540, height=205)

    # MODULE 2
    story.append(Paragraph("2. Module 2: Multivariate Isolation Forest 2D Decision Space", h1_style))
    story.append(Paragraph("Online tree ensemble (n=45, contamination=0.04) operating across 4 dimensions [CPU%, RAM%, Disk I/O, Net I/O]. Incorporates moving Z-scores, Exponential Moving Average smoothing (α=0.22), and a 7.0s persistence dwell filter. Computes an adaptive 2D safe boundary ellipse and tracks live operating coordinates.", body_style))
    add_screenshot_block("live_02_ml_studio_causal.png", "Isolation Forest 2D Decision Bubble & Causal Dependency Graph", width=540, height=220)

    # MODULE 3 & 4
    story.append(PageBreak())
    story.append(Paragraph("3. Module 3: Explainable AI (XAI) Attribution & Causal DAG Cascades", h1_style))
    story.append(Paragraph("SHAP-inspired feature attribution quantifies metric contributions to system stress (Memory: 35%, CPU: 30%, Storage: 20%, Network: 15%). The interactive Directed Acyclic Graph (DAG) traces failure propagation from hardware subsystems to the Application Service Mesh, disambiguating root causes from masked symptoms.", body_style))
    add_screenshot_block("screenshot_03_causal_dag_and_xai.png", "Explainable AI Feature Attribution Bars & Directed Failure Cascade", width=540, height=205)

    story.append(Paragraph("4. Module 4: Probabilistic Bayesian Resource Forecaster (TTE)", h1_style))
    story.append(Paragraph("Bayesian Polynomial Ridge Regression (scikit-learn BayesianRidge, deg=2) models non-linear acceleration trajectories. Computes 95% Bayesian Credible Fan Intervals (±1.96σ) for a 60-minute forecast horizon, calculating exact Time-To-Exhaustion (TTE) for RAM and Storage.", body_style))
    add_screenshot_block("live_03_forecaster_finops.png", "Bayesian Ridge 60-Minute Projection Fan Chart & FinOps Spend Card", width=540, height=220)

    # MODULE 5 & 6
    story.append(PageBreak())
    story.append(Paragraph("5. Module 5: FinOps Cloud Cost & Right-Sizing Intelligence", h1_style))
    story.append(Paragraph("Models AWS EC2 instance footprints (t3.xlarge @ $121.50/mo, t3.medium @ $30.37/mo). Quantifies unallocated idle capacity waste and prescribes automated right-sizing recommendations yielding $91.13/month (75%) ROI cost reduction.", body_style))
    add_screenshot_block("screenshot_05_finops_cloud_cost.png", "FinOps Cloud Cost Optimization & Right-Sizing ROI Card", width=540, height=180)

    story.append(Paragraph("6. Module 6: Causal Root Cause Analysis & Prescriptive Remediation", h1_style))
    story.append(Paragraph("Classifies bottlenecks (OPTIMAL, CPU-BOUND, MEMORY-BOUND, STORAGE-BOUND, NETWORK-BOUND). Employs kernel and OEM safety shields to protect OS infrastructure, identifies idle applications holding >250 MB RAM for >15s, and disambiguates browser renderer tabs from GPU/main windows for safe one-click closing.", body_style))
    add_screenshot_block("live_04_process_table_idle.png", "Tracked Desktop Applications, Idle Timers & Disambiguated Browser Tabs", width=540, height=220)

    # MODULE 7 & 8
    story.append(PageBreak())
    story.append(Paragraph("7. Module 7: Autonomous Self-Healing (Autopilot) & Audit Trail", h1_style))
    story.append(Paragraph("Closed-loop autonomic control: when an anomaly persists for >= 3.0s, Autopilot automatically executes remediation (throttling runaway threads, recycling leaking workers, flushing bloated caches). Logs events to a tamper-proof audit trail and dispatches webhook payloads to Slack/Discord #alerts-devops.", body_style))
    add_screenshot_block("live_06_autopilot_self_healed.png", "Autopilot Autonomous Self-Healing Event & Tamper-Proof Incident Audit Log", width=540, height=210)

    story.append(Paragraph("8. Module 8: Workload Stress Sandbox (Research Injection Suite)", h1_style))
    story.append(Paragraph("Research harness allowing engineers to inject synthetic failure vectors in real time (CPU Thread Spikes, Memory Leaks, Storage Bloat, Network Ingress Floods) to verify AI detection, causal tracing, and self-healing.", body_style))
    add_screenshot_block("live_05_cpu_spike_anomaly.png", "Active CPU Thread Spike Anomaly Simulation & Automated Remediation", width=540, height=210)

    # TEST RESULTS TABLE
    story.append(Paragraph("9. Test Verification Suite & Validation Results", h1_style))
    test_data = [
        [Paragraph("<b>Test Case</b>", body_style), Paragraph("<b>Module Under Test</b>", body_style), Paragraph("<b>Deterministic Verification Criteria</b>", body_style), Paragraph("<b>Status</b>", body_style)],
        [Paragraph("1. Telemetry Ingestion", body_style), Paragraph("MetricsCollector", body_style), Paragraph("Per-core CPU, RAM, Disk, Net IO collected", body_style), Paragraph("<font color='#10b981'><b>PASSED</b></font>", body_style)],
        [Paragraph("2. Causal RCA Disambig.", body_style), Paragraph("AnalyticsEngine", body_style), Paragraph("Nominal state classified as OPTIMAL (100% Health)", body_style), Paragraph("<font color='#10b981'><b>PASSED</b></font>", body_style)],
        [Paragraph("3. Synthetic CPU Spike", body_style), Paragraph("WorkloadSimulator", body_style), Paragraph("Detects CPU-BOUND bottleneck (77.5% Impact)", body_style), Paragraph("<font color='#10b981'><b>PASSED</b></font>", body_style)],
        [Paragraph("4. Bayesian Forecasting", body_style), Paragraph("ResourceForecaster", body_style), Paragraph("Degree=2 regression fits curvature & 95% fan band", body_style), Paragraph("<font color='#10b981'><b>PASSED</b></font>", body_style)],
        [Paragraph("5. Browser Tab Shielding", body_style), Paragraph("Collector & Engine", body_style), Paragraph("Renderer tabs targeted; GPU & main windows protected", body_style), Paragraph("<font color='#10b981'><b>PASSED</b></font>", body_style)],
        [Paragraph("6. Phase 2 ML Engine", body_style), Paragraph("MLEngine", body_style), Paragraph("Isolation Forest scores vector; XAI weights assigned", body_style), Paragraph("<font color='#10b981'><b>PASSED</b></font>", body_style)],
        [Paragraph("7. Autopilot Self-Healing", body_style), Paragraph("ClusterManager", body_style), Paragraph("Autonomous healing triggers on >=3.0s anomaly", body_style), Paragraph("<font color='#10b981'><b>PASSED</b></font>", body_style)],
    ]
    test_table = Table(test_data, colWidths=[95, 85, 290, 70])
    test_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(test_table)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[SUCCESS] PDF Report generated successfully: {PDF_OUTPUT_PATH} ({os.path.getsize(PDF_OUTPUT_PATH)} bytes)")

if __name__ == "__main__":
    build_pdf()

