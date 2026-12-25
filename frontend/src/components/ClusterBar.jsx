import React from 'react';
import { Server, Cpu, ShieldCheck, Zap, Bell, CheckCircle2 } from 'lucide-react';

export default function ClusterBar({ 
  nodes, 
  activeNodeId, 
  onSelectNode, 
  autopilotEnabled, 
  onToggleAutopilot, 
  onTestWebhook 
}) {
  return (
    <div className="glass-card" style={{ padding: '0.85rem 1.25rem', marginBottom: '1.25rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        
        {/* Node Cluster Switcher */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.85rem', fontWeight: 700, color: '#94a3b8' }}>
            <Server size={16} style={{ color: '#00f2fe' }} />
            <span>CLUSTER NODES:</span>
          </div>

          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            {(nodes || []).map((node) => {
              const isActive = node.node_id === activeNodeId;
              const hasSim = (node.active_simulations || []).length > 0;
              return (
                <button
                  key={node.node_id}
                  onClick={() => onSelectNode(node.node_id)}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                    padding: '0.45rem 0.85rem',
                    borderRadius: '10px',
                    border: isActive 
                      ? '1px solid #00f2fe' 
                      : '1px solid var(--border-glass)',
                    background: isActive 
                      ? 'linear-gradient(135deg, rgba(0, 242, 254, 0.2), rgba(79, 172, 254, 0.15))' 
                      : 'rgba(255, 255, 255, 0.03)',
                    color: isActive ? '#00f2fe' : '#cbd5e1',
                    fontSize: '0.82rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                    transition: 'all 0.2s ease',
                    boxShadow: isActive ? '0 0 15px rgba(0, 242, 254, 0.25)' : 'none'
                  }}
                >
                  <span style={{
                    width: '8px',
                    height: '8px',
                    borderRadius: '50%',
                    background: hasSim ? '#ef4444' : '#10b981',
                    boxShadow: hasSim ? '0 0 8px #ef4444' : '0 0 6px #10b981'
                  }} />
                  <span>{node.name}</span>
                  <span style={{ 
                    fontSize: '0.7rem', 
                    padding: '0.1rem 0.4rem', 
                    borderRadius: '4px', 
                    background: 'rgba(255, 255, 255, 0.08)',
                    color: '#94a3b8'
                  }}>
                    {node.role}
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Phase 2 Autopilot & Webhook Controls */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
          
          {/* Autopilot Master Switch */}
          <button
            onClick={() => onToggleAutopilot(!autopilotEnabled)}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.45rem 0.95rem',
              borderRadius: '10px',
              border: autopilotEnabled ? '1px solid #10b981' : '1px solid rgba(255, 255, 255, 0.1)',
              background: autopilotEnabled 
                ? 'linear-gradient(135deg, rgba(16, 185, 129, 0.25), rgba(5, 150, 105, 0.15))'
                : 'rgba(255, 255, 255, 0.04)',
              color: autopilotEnabled ? '#10b981' : '#94a3b8',
              fontSize: '0.82rem',
              fontWeight: 700,
              cursor: 'pointer',
              transition: 'all 0.25s ease'
            }}
          >
            <Zap size={15} className={autopilotEnabled ? "spin-icon" : ""} style={{ color: autopilotEnabled ? '#10b981' : '#94a3b8' }} />
            <span>AUTOPILOT: {autopilotEnabled ? 'ACTIVE (Self-Healing)' : 'DISABLED'}</span>
          </button>

          {/* Test Alert Dispatcher */}
          <button
            onClick={onTestWebhook}
            title="Dispatch a real or simulated Slack/Discord incident alert webhook"
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.4rem',
              padding: '0.45rem 0.85rem',
              borderRadius: '10px',
              border: '1px solid rgba(255, 255, 255, 0.12)',
              background: 'rgba(255, 255, 255, 0.04)',
              color: '#f8fafc',
              fontSize: '0.82rem',
              fontWeight: 600,
              cursor: 'pointer'
            }}
          >
            <Bell size={14} style={{ color: '#f59e0b' }} />
            <span>Test Webhook Alert</span>
          </button>
        </div>

      </div>
    </div>
  );
}
