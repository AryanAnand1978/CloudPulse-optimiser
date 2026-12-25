import React from 'react';
import { Cpu, HardDrive, Database, Wifi, CheckCircle, AlertOctagon } from 'lucide-react';

export default function BottleneckBanner({ analytics }) {
  if (!analytics) return null;

  const { bottleneck_type, severity, primary_score, root_cause_explanation } = analytics;

  const getBottleneckMeta = () => {
    switch (bottleneck_type) {
      case 'CPU-BOUND':
        return { icon: Cpu, color: '#f59e0b', label: 'Primary Bottleneck: CPU Compute Saturation' };
      case 'MEMORY-BOUND':
        return { icon: HardDrive, color: '#8b5cf6', label: 'Primary Bottleneck: Memory Allocation Pressure' };
      case 'STORAGE-BOUND':
        return { icon: Database, color: '#ef4444', label: 'Primary Bottleneck: Storage Volume / I/O Thrashing' };
      case 'NETWORK-BOUND':
        return { icon: Wifi, color: '#3b82f6', label: 'Primary Bottleneck: Network Bandwidth Saturation' };
      default:
        return { icon: CheckCircle, color: '#10b981', label: 'System Balanced: No Active Bottlenecks' };
    }
  };

  const meta = getBottleneckMeta();
  const IconComponent = meta.icon;

  return (
    <div className={`bottleneck-banner ${bottleneck_type}`}>
      <div className="banner-icon" style={{ color: meta.color }}>
        <IconComponent size={28} />
      </div>

      <div className="banner-content">
        <h2>
          <span>{meta.label}</span>
          <span className={`severity-pill ${severity}`}>{severity}</span>
        </h2>
        <p style={{ color: '#cbd5e1', fontSize: '0.9rem' }}>
          {root_cause_explanation}
        </p>
      </div>

      {bottleneck_type !== 'OPTIMAL' && (
        <div style={{ textAlign: 'right' }}>
          <div style={{ fontSize: '0.75rem', color: '#94a3b8', textTransform: 'uppercase', fontWeight: 600 }}>
            Impact Score
          </div>
          <div style={{ fontFamily: 'var(--font-heading)', fontSize: '1.8rem', fontWeight: 800, color: meta.color }}>
            {primary_score}%
          </div>
        </div>
      )}
    </div>
  );
}
