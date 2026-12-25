import React from 'react';
import { Activity, ShieldCheck, AlertTriangle, AlertCircle, RefreshCw } from 'lucide-react';

export default function Header({ healthScore, severity, isLive, onToggleLive }) {
  const getBadgeStyle = () => {
    if (healthScore >= 75) return { class: 'optimal', label: 'HEALTHY CLUSTER', icon: ShieldCheck };
    if (healthScore >= 50) return { class: 'warning', label: 'DEGRADED', icon: AlertTriangle };
    return { class: 'critical', label: 'CRITICAL BOTTLENECK', icon: AlertCircle };
  };

  const badge = getBadgeStyle();
  const IconComponent = badge.icon;

  return (
    <header className="header-bar">
      <div className="logo-group">
        <div className="logo-icon">
          <Activity size={24} />
        </div>
        <div className="logo-text">
          <h1>CloudPulse-AI</h1>
          <p>AI-Based Cloud Bottleneck Detector & Resource Optimizer</p>
        </div>
      </div>

      <div className="header-controls">
        <div className={`health-badge ${badge.class}`}>
          <IconComponent size={16} />
          <span>{badge.label} ({healthScore}%)</span>
        </div>

        <button 
          onClick={onToggleLive} 
          className="glass-card" 
          style={{ 
            display: 'flex', 
            alignItems: 'center', 
            gap: '0.5rem', 
            padding: '0.5rem 0.9rem',
            cursor: 'pointer',
            fontSize: '0.85rem',
            fontWeight: '600',
            color: isLive ? '#00f2fe' : '#94a3b8'
          }}
        >
          <RefreshCw size={14} className={isLive ? 'spin-icon' : ''} />
          <span>{isLive ? 'Live Streaming' : 'Paused'}</span>
        </button>
      </div>
    </header>
  );
}
