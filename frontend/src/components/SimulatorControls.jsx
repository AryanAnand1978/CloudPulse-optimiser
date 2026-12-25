import React from 'react';
import { Flame, Database, Zap, Wifi, RotateCcw, ShieldAlert } from 'lucide-react';

export default function SimulatorControls({ activeSimulations, onToggleSim, onResetAll }) {
  const isSimActive = (type) => activeSimulations && activeSimulations.includes(type);

  return (
    <div className="simulator-panel">
      <div className="simulator-header">
        <div>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#f8fafc' }}>
            <ShieldAlert size={20} style={{ color: '#8b5cf6' }} />
            <span>Cloud Workload Stress Sandbox (Research Injection Suite)</span>
          </h3>
          <p style={{ fontSize: '0.82rem', color: '#94a3b8', marginTop: '0.2rem' }}>
            Inject synthetic workload anomalies to test Causal RCA bottleneck detection and TTE forecasting in real-time.
          </p>
        </div>

        {activeSimulations && activeSimulations.length > 0 && (
          <button onClick={onResetAll} className="btn-reset">
            <RotateCcw size={14} style={{ display: 'inline', marginRight: '0.4rem' }} />
            Reset All Injectors
          </button>
        )}
      </div>

      <div className="simulator-buttons">
        <button
          className={`btn-sim ${isSimActive('cpu_spike') ? 'active' : ''}`}
          onClick={() => onToggleSim('cpu_spike', !isSimActive('cpu_spike'))}
        >
          <Flame size={16} style={{ color: isSimActive('cpu_spike') ? '#ef4444' : '#f59e0b' }} />
          <span>{isSimActive('cpu_spike') ? 'Stop CPU Spike' : 'Inject CPU Thread Spike'}</span>
        </button>

        <button
          className={`btn-sim ${isSimActive('memory_leak') ? 'active' : ''}`}
          onClick={() => onToggleSim('memory_leak', !isSimActive('memory_leak'))}
        >
          <Zap size={16} style={{ color: isSimActive('memory_leak') ? '#ef4444' : '#8b5cf6' }} />
          <span>{isSimActive('memory_leak') ? 'Stop Memory Leak' : 'Inject Memory Leak'}</span>
        </button>

        <button
          className={`btn-sim ${isSimActive('disk_bloat') ? 'active' : ''}`}
          onClick={() => onToggleSim('disk_bloat', !isSimActive('disk_bloat'))}
        >
          <Database size={16} style={{ color: isSimActive('disk_bloat') ? '#ef4444' : '#00f2fe' }} />
          <span>{isSimActive('disk_bloat') ? 'Stop Disk Fill' : 'Inject Storage Bloat & I/O'}</span>
        </button>

        <button
          className={`btn-sim ${isSimActive('network_flood') ? 'active' : ''}`}
          onClick={() => onToggleSim('network_flood', !isSimActive('network_flood'))}
        >
          <Wifi size={16} style={{ color: isSimActive('network_flood') ? '#ef4444' : '#10b981' }} />
          <span>{isSimActive('network_flood') ? 'Stop Net Flood' : 'Inject Network Flood'}</span>
        </button>
      </div>
    </div>
  );
}
