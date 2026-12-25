import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import ClusterBar from './components/ClusterBar';
import BottleneckBanner from './components/BottleneckBanner';
import MetricCards from './components/MetricCards';
import MLInsightsStudio from './components/MLInsightsStudio';
import ForecastingPanel from './components/ForecastingPanel';
import RecommendationsPanel from './components/RecommendationsPanel';
import FinOpsCard from './components/FinOpsCard';
import IncidentAuditLog from './components/IncidentAuditLog';
import ProcessTable from './components/ProcessTable';
import SimulatorControls from './components/SimulatorControls';

const API_BASE = 'http://127.0.0.1:8000';

export default function App() {
  const [data, setData] = useState(null);
  const [isLive, setIsLive] = useState(true);
  const [error, setError] = useState(null);
  const [toastMessage, setToastMessage] = useState(null);
  const [activeNodeId, setActiveNodeId] = useState('node-local');

  const showToast = (msg) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 4500);
  };

  const fetchOverview = async (nodeId = activeNodeId) => {
    try {
      const res = await fetch(`${API_BASE}/api/overview?node_id=${nodeId}`);
      if (!res.ok) throw new Error('API server returned error');
      const json = await res.json();
      setData(json);
      setError(null);

      // Notify if an autonomous self-healing event just fired
      if (json.autopilot_event?.healed) {
        showToast(`⚡ Autopilot Self-Healed: ${json.autopilot_event.action}`);
      }
    } catch (err) {
      console.warn('Fetching fallback or waiting for backend...', err);
      setError('Connecting to CloudPulse-AI Phase 2 backend engine...');
    }
  };

  // Run initial fetch on mount
  useEffect(() => {
    fetchOverview(activeNodeId);
  }, [activeNodeId]);

  // Poll only when isLive is true — fetch-then-wait pattern
  useEffect(() => {
    if (!isLive) return;

    let cancelled = false;

    const poll = async () => {
      await fetchOverview(activeNodeId);
      if (!cancelled) {
        timeoutRef.current = setTimeout(poll, 1500);
      }
    };

    const timeoutRef = { current: null };
    timeoutRef.current = setTimeout(poll, 1500);

    return () => {
      cancelled = true;
      if (timeoutRef.current) clearTimeout(timeoutRef.current);
    };
  }, [isLive, activeNodeId]);

  const handleSelectNode = async (nodeId) => {
    setActiveNodeId(nodeId);
    try {
      await fetch(`${API_BASE}/api/nodes/select`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ node_id: nodeId }),
      });
      fetchOverview(nodeId);
    } catch (err) {
      console.error('Failed to select node', err);
    }
  };

  const handleToggleAutopilot = async (enabled) => {
    try {
      const res = await fetch(`${API_BASE}/api/autopilot`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ enabled }),
      });
      const json = await res.json();
      if (json.message) showToast(json.message);
      fetchOverview(activeNodeId);
    } catch (err) {
      console.error('Failed to toggle autopilot', err);
    }
  };

  const handleTestWebhook = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/webhook/test`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ channel_name: 'alerts-devops' }),
      });
      const json = await res.json();
      showToast(json.message || 'Webhook incident alert dispatched!');
    } catch (err) {
      console.error('Webhook test failed', err);
      showToast('Webhook alert test simulated.');
    }
  };

  const handleToggleSimulation = async (type, enable) => {
    try {
      await fetch(`${API_BASE}/api/simulate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ simulation_type: type, enable, node_id: activeNodeId }),
      });
      fetchOverview(activeNodeId);
    } catch (err) {
      console.error('Failed to toggle simulation', err);
    }
  };

  const handleResetSimulations = async () => {
    try {
      await fetch(`${API_BASE}/api/simulate/reset`, { method: 'POST' });
      fetchOverview(activeNodeId);
    } catch (err) {
      console.error('Failed to reset simulations', err);
    }
  };

  const handleExecuteFix = async (rec) => {
    if (rec.action_type === 'CLOSE_APPLICATION') {
      const confirmed = window.confirm(
        `Close ${rec.target_process}? This may close unsaved work and all of its child processes.`
      );
      if (!confirmed) return;
    }
    try {
      const res = await fetch(`${API_BASE}/api/remediate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action_type: rec.action_type,
          target_pid: rec.target_pid,
          target_process: rec.target_process,
          member_pids: rec.member_pids,
          node_id: activeNodeId
        }),
      });
      const json = await res.json();
      if (json.message) showToast(json.message);
      fetchOverview(activeNodeId);
    } catch (err) {
      console.error('Failed to execute remediation', err);
    }
  };

  const handleCloseTabs = async (pids, processName) => {
    try {
      const res = await fetch(`${API_BASE}/api/remediate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action_type: 'CLOSE_TABS',
          target_pids: pids,
          target_process: processName,
          node_id: activeNodeId
        }),
      });
      const json = await res.json();
      if (json.message) showToast(json.message);
      fetchOverview(activeNodeId);
    } catch (err) {
      console.error('Failed to close browser tabs', err);
    }
  };

  const handleTerminateProcess = async (pid, name) => {
    try {
      const res = await fetch(`${API_BASE}/api/remediate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          action_type: 'TERMINATE_PROCESS',
          target_pid: pid,
          target_process: name,
          node_id: activeNodeId
        }),
      });
      const json = await res.json();
      if (json.message) showToast(json.message);
      fetchOverview(activeNodeId);
    } catch (err) {
      console.error('Failed to terminate process', err);
    }
  };

  const healthScore = data?.analytics?.health_score ?? 100;
  const severity = data?.analytics?.severity ?? 'NORMAL';

  return (
    <div className="dashboard-container">
      <Header
        healthScore={healthScore}
        severity={severity}
        isLive={isLive}
        onToggleLive={() => setIsLive(!isLive)}
      />

      {/* Phase 2 Multi-Node Cluster Selector & Autopilot Bar */}
      <ClusterBar
        nodes={data?.cluster?.nodes}
        activeNodeId={activeNodeId}
        onSelectNode={handleSelectNode}
        autopilotEnabled={data?.cluster?.autopilot_enabled}
        onToggleAutopilot={handleToggleAutopilot}
        onTestWebhook={handleTestWebhook}
      />

      {toastMessage && (
        <div style={{
          background: 'linear-gradient(135deg, rgba(0, 242, 254, 0.2), rgba(79, 172, 254, 0.15))',
          border: '1px solid rgba(0, 242, 254, 0.45)',
          padding: '0.85rem 1.25rem',
          borderRadius: '12px',
          color: '#00f2fe',
          fontSize: '0.88rem',
          fontWeight: 700,
          marginBottom: '1.25rem',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          boxShadow: '0 0 20px rgba(0, 242, 254, 0.2)'
        }}>
          <span>{toastMessage}</span>
          <button 
            onClick={() => setToastMessage(null)}
            style={{ background: 'none', border: 'none', color: '#00f2fe', cursor: 'pointer', fontSize: '1rem', fontWeight: 800 }}
          >
            ✕
          </button>
        </div>
      )}

      {error && (
        <div style={{
          background: 'rgba(239, 68, 68, 0.1)',
          border: '1px solid rgba(239, 68, 68, 0.3)',
          padding: '0.85rem 1.25rem',
          borderRadius: '12px',
          color: '#ff8a8a',
          fontSize: '0.88rem',
          marginBottom: '1.5rem',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center'
        }}>
          <span>⚠️ {error}</span>
          <span style={{ fontSize: '0.78rem', color: '#94a3b8' }}>Check backend on port 8000</span>
        </div>
      )}

      {/* Simulator Stress Sandbox Bar */}
      <SimulatorControls
        activeSimulations={data?.active_simulations}
        onToggleSim={handleToggleSimulation}
        onResetAll={handleResetSimulations}
      />

      {/* Active Bottleneck Banner */}
      <BottleneckBanner analytics={data?.analytics} />

      {/* Phase 2 Visual Machine Learning & Causal AI Studio */}
      <MLInsightsStudio mlData={data?.ml} rca={data?.analytics} />

      {/* Top 4 Telemetry Metrics Cards */}
      <MetricCards telemetry={data?.telemetry} />

      {/* Phase 2 Two-Column Matrix: Prescriptive Fixes & Probabilistic Fan Forecasting */}
      <div className="dashboard-columns" style={{ marginBottom: '1.5rem' }}>
        <RecommendationsPanel
          recommendations={data?.analytics?.recommendations}
          onExecuteFix={handleExecuteFix}
          onCloseTabs={handleCloseTabs}
        />

        <ForecastingPanel forecast={data?.forecast} />
      </div>

      {/* Phase 2 FinOps & Autopilot Incident Audit Row */}
      <div className="dashboard-columns" style={{ marginBottom: '1.5rem' }}>
        <FinOpsCard finops={data?.ml?.finops} />
        <IncidentAuditLog incidents={data?.incident_history} autopilotEvent={data?.autopilot_event} />
      </div>

      {/* Top Processes Table */}
      <ProcessTable
        processes={data?.telemetry?.processes}
        topApplications={data?.telemetry?.top_applications}
        onTerminateProcess={handleTerminateProcess}
        onCloseApplication={handleExecuteFix}
      />
    </div>
  );
}
