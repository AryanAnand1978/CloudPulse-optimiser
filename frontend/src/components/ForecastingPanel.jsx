import React from 'react';
import { TrendingUp, Clock, AlertTriangle, Zap, ShieldCheck } from 'lucide-react';

export default function ForecastingPanel({ forecast }) {
  if (!forecast || forecast.status === 'CALIBRATING') {
    return (
      <div className="glass-card" style={{ padding: '1.25rem', height: '100%' }}>
        <h3 style={{ fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem', color: '#f8fafc' }}>
          <TrendingUp size={18} style={{ color: '#00f2fe' }} />
          <span>Predictive Resource Saturation (TTE)</span>
        </h3>
        <p style={{ fontSize: '0.85rem', color: '#94a3b8' }}>
          Calibrating dual-horizon regression model with incoming telemetry samples...
        </p>
      </div>
    );
  }

  const { 
    disk_tte_text, 
    memory_trend_text, 
    ram_tte_minutes, 
    confidence_level, 
    projections,
    model_name,
    trend_curvature,
    bayesian_alpha,
    bayesian_lambda
  } = forecast;

  return (
    <div className="glass-card" style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
        <h3 style={{ fontSize: '1.05rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#f8fafc' }}>
          <TrendingUp size={20} style={{ color: '#00f2fe' }} />
          <span>Probabilistic TTE Forecasting</span>
        </h3>
        <span style={{ fontSize: '0.72rem', background: 'rgba(0, 242, 254, 0.12)', color: '#00f2fe', padding: '0.2rem 0.6rem', borderRadius: '9999px', fontWeight: 600, border: '1px solid rgba(0, 242, 254, 0.25)' }}>
          {confidence_level || '95% Bayesian Credible Interval'}
        </span>
      </div>

      {/* Model Architecture & Hyperparameter Badge */}
      <div style={{ 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'space-between', 
        background: 'rgba(99, 102, 241, 0.08)', 
        border: '1px solid rgba(99, 102, 241, 0.25)', 
        padding: '0.45rem 0.75rem', 
        borderRadius: '8px', 
        marginBottom: '1rem',
        fontSize: '0.72rem',
        color: '#c7d2fe'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
          <Zap size={13} style={{ color: '#a5b4fc' }} />
          <span style={{ fontWeight: 600 }}>{model_name || 'Bayesian Polynomial Ridge Regressor'}</span>
        </div>
        <div style={{ display: 'flex', gap: '0.6rem', color: '#94a3b8' }}>
          {trend_curvature && (
            <span style={{ color: trend_curvature.includes('ACCELERATING') ? '#f43f5e' : '#38bdf8', fontWeight: 600 }}>
              Curvature: {trend_curvature}
            </span>
          )}
          {bayesian_alpha !== undefined && (
            <span>α: {bayesian_alpha} | λ: {bayesian_lambda}</span>
          )}
        </div>
      </div>

      {/* Key Forecast Summary Badges */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', marginBottom: '1.25rem' }}>
        <div style={{ background: 'rgba(255, 255, 255, 0.03)', padding: '0.85rem', borderRadius: '12px', border: '1px solid var(--border-glass)' }}>
          <div style={{ fontSize: '0.75rem', color: '#94a3b8', display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.35rem' }}>
            <Clock size={14} style={{ color: '#f59e0b' }} />
            <span>Storage Exhaustion</span>
          </div>
          <div style={{ fontSize: '0.9rem', fontWeight: 700, color: '#f8fafc' }}>
            {disk_tte_text}
          </div>
        </div>

        <div style={{ background: 'rgba(255, 255, 255, 0.03)', padding: '0.85rem', borderRadius: '12px', border: '1px solid var(--border-glass)' }}>
          <div style={{ fontSize: '0.75rem', color: '#94a3b8', display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.35rem' }}>
            <Zap size={14} style={{ color: '#8b5cf6' }} />
            <span>RAM Trajectory</span>
          </div>
          <div style={{ fontSize: '0.9rem', fontWeight: 700, color: ram_tte_minutes ? '#ef4444' : '#f8fafc' }}>
            {ram_tte_minutes ? `CRITICAL: OOM in ${ram_tte_minutes} min` : memory_trend_text}
          </div>
        </div>
      </div>

      {/* 60-Minute Projection Timeline with Confidence Intervals */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
        <h4 style={{ fontSize: '0.85rem', color: '#94a3b8', fontWeight: 600, margin: 0 }}>
          60-Minute Probabilistic Saturation Projection
        </h4>
        <span style={{ fontSize: '0.7rem', color: '#64748b' }}>Mean [95% Fan Interval]</span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.55rem', flex: 1, justifyContent: 'space-between' }}>
        {(projections || []).map((p, idx) => (
          <div key={idx} style={{ 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'space-between', 
            fontSize: '0.8rem', 
            background: 'rgba(255, 255, 255, 0.02)', 
            padding: '0.45rem 0.75rem', 
            borderRadius: '8px',
            border: '1px solid rgba(255,255,255,0.03)'
          }}>
            <span style={{ fontWeight: 700, color: '#00f2fe', width: '45px' }}>{p.minute}</span>
            
            <div style={{ flex: 1, margin: '0 0.85rem', display: 'flex', gap: '1rem', alignItems: 'center' }}>
              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: '#cbd5e1', marginBottom: '0.15rem' }}>
                  <span>RAM: <strong>{p.projected_ram_percent}%</strong></span>
                  <span style={{ color: '#94a3b8', fontSize: '0.68rem' }}>[{p.ram_lower_bound ?? p.projected_ram_percent}% – {p.ram_upper_bound ?? p.projected_ram_percent}%]</span>
                </div>
                <div className="progress-bar-bg" style={{ height: '5px', margin: 0 }}>
                  <div className="progress-bar-fill purple" style={{ width: `${p.projected_ram_percent}%` }} />
                </div>
              </div>

              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: '#cbd5e1', marginBottom: '0.15rem' }}>
                  <span>Disk: <strong>{p.projected_disk_percent}%</strong></span>
                </div>
                <div className="progress-bar-bg" style={{ height: '5px', margin: 0 }}>
                  <div className="progress-bar-fill amber" style={{ width: `${p.projected_disk_percent}%` }} />
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
