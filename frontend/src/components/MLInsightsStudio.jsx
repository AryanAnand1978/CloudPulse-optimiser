import React from 'react';
import { Brain, Layers, GitMerge, AlertCircle, ShieldAlert, CheckCircle, ArrowRight } from 'lucide-react';

export default function MLInsightsStudio({ mlData, rca }) {
  if (!mlData) return null;

  const { ml_anomaly, explainable_ai, causal_graph } = mlData;
  const isAnomaly = ml_anomaly?.is_anomaly;
  const score = ml_anomaly?.score ?? 0;
  const confidence = ml_anomaly?.confidence ?? 85.0;
  const livePoint = ml_anomaly?.live_point ?? { x: 25, y: 55 };
  const bubble = ml_anomaly?.decision_bubble ?? { cx: 35, cy: 55, rx: 25, ry: 20 };
  const inSafeZone = bubble.in_safe_zone;

  // Scale coordinates into SVG 0-100% space
  // Note: SVG Y is inverted (0 is top, 100 is bottom)
  const svgCx = bubble.cx;
  const svgCy = 100 - bubble.cy;
  const svgRx = bubble.rx;
  const svgRy = bubble.ry;
  const svgPx = Math.min(96, Math.max(4, livePoint.x));
  const svgPy = Math.min(96, Math.max(4, 100 - livePoint.y));

  return (
    <div style={{ marginBottom: '1.5rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.85rem' }}>
        <h3 style={{ fontSize: '1.15rem', fontWeight: 800, display: 'flex', alignItems: 'center', gap: '0.6rem', color: '#f8fafc' }}>
          <Brain size={22} style={{ color: '#00f2fe' }} />
          <span>Phase 2 Machine Learning & Causal AI Studio</span>
        </h3>
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <span style={{ 
            fontSize: '0.75rem', 
            background: isAnomaly ? 'rgba(239, 68, 68, 0.2)' : 'rgba(16, 185, 129, 0.2)', 
            color: isAnomaly ? '#ef4444' : '#10b981', 
            padding: '0.25rem 0.75rem', 
            borderRadius: '9999px', 
            fontWeight: 700,
            border: isAnomaly ? '1px solid rgba(239, 68, 68, 0.4)' : '1px solid rgba(16, 185, 129, 0.4)',
            display: 'flex',
            alignItems: 'center',
            gap: '0.35rem'
          }}>
            {isAnomaly ? <ShieldAlert size={13} /> : <CheckCircle size={13} />}
            <span>{isAnomaly ? `ANOMALOUS REGIME (Score: ${score}%)` : `STABLE BASELINE (Score: ${score}%)`}</span>
          </span>
          <span style={{ fontSize: '0.72rem', color: '#94a3b8', background: 'rgba(255,255,255,0.05)', padding: '0.25rem 0.5rem', borderRadius: '6px' }}>
            Confidence: {confidence}%
          </span>
        </div>
      </div>

      {/* Grid of 3 Interactive Visual ML Panels */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.25rem' }}>
        
        {/* 1. Isolation Forest 2D Decision Boundary Bubble */}
        <div className="glass-card" style={{ padding: '1.25rem', display: 'flex', flexDirection: 'column' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
            <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#f8fafc', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
              <Layers size={17} style={{ color: '#00f2fe' }} />
              <span>Isolation Forest Decision Bubble</span>
            </h4>
            <span style={{ fontSize: '0.7rem', color: inSafeZone ? '#10b981' : '#ef4444', fontWeight: 600 }}>
              {inSafeZone ? '● Inside Safe Boundary' : '▲ Boundary Breached'}
            </span>
          </div>

          <p style={{ fontSize: '0.78rem', color: '#94a3b8', marginBottom: '0.75rem' }}>
            Real-time multi-dimensional boundary (CPU vs RAM). Points flying outside the green contour are flagged as anomalies.
          </p>

          <div style={{ 
            position: 'relative', 
            width: '100%', 
            height: '170px', 
            background: 'rgba(15, 23, 42, 0.75)', 
            borderRadius: '12px', 
            border: '1px solid rgba(255, 255, 255, 0.08)',
            overflow: 'hidden'
          }}>
            <svg width="100%" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none">
              {/* Grid Lines */}
              <line x1="25" y1="0" x2="25" y2="100" stroke="rgba(255,255,255,0.04)" strokeWidth="0.5" />
              <line x1="50" y1="0" x2="50" y2="100" stroke="rgba(255,255,255,0.06)" strokeWidth="0.5" />
              <line x1="75" y1="0" x2="75" y2="100" stroke="rgba(255,255,255,0.04)" strokeWidth="0.5" />
              <line x1="0" y1="50" x2="100" y2="50" stroke="rgba(255,255,255,0.06)" strokeWidth="0.5" />

              {/* Safe Zone Ellipse (Learned Baseline) */}
              <ellipse 
                cx={svgCx} 
                cy={svgCy} 
                rx={svgRx} 
                ry={svgRy} 
                fill="rgba(16, 185, 129, 0.12)" 
                stroke="#10b981" 
                strokeWidth="1.2" 
                strokeDasharray="2,2" 
              />

              {/* Line connecting live point to bubble center */}
              <line 
                x1={svgCx} 
                y1={svgCy} 
                x2={svgPx} 
                y2={svgPy} 
                stroke={inSafeZone ? "rgba(16, 185, 129, 0.3)" : "rgba(239, 68, 68, 0.6)"} 
                strokeWidth="0.8" 
              />

              {/* Center Anchor */}
              <circle cx={svgCx} cy={svgCy} r="1.5" fill="#10b981" />

              {/* Live Operating Point */}
              <circle 
                cx={svgPx} 
                cy={svgPy} 
                r="3.2" 
                fill={inSafeZone ? "#00f2fe" : "#ef4444"} 
                stroke="#ffffff" 
                strokeWidth="1"
              />
              <circle 
                cx={svgPx} 
                cy={svgPy} 
                r="6.5" 
                fill="none" 
                stroke={inSafeZone ? "#00f2fe" : "#ef4444"} 
                strokeWidth="0.6" 
                opacity="0.6"
                className="spin-icon"
              />
            </svg>

            {/* Corner axis labels */}
            <div style={{ position: 'absolute', bottom: '6px', left: '10px', fontSize: '0.68rem', color: '#64748b' }}>CPU % →</div>
            <div style={{ position: 'absolute', top: '8px', left: '10px', fontSize: '0.68rem', color: '#64748b' }}>↑ RAM %</div>
            <div style={{ position: 'absolute', bottom: '6px', right: '10px', fontSize: '0.72rem', color: inSafeZone ? '#00f2fe' : '#ef4444', fontWeight: 700 }}>
              Live: ({livePoint.x}%, {livePoint.y}%)
            </div>
          </div>
        </div>

        {/* 2. Explainable AI (XAI) Feature Importance Chart */}
        <div className="glass-card" style={{ padding: '1.25rem', display: 'flex', flexDirection: 'column' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
            <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#f8fafc', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
              <Brain size={17} style={{ color: '#8b5cf6' }} />
              <span>Explainable AI (XAI) Attribution</span>
            </h4>
            <span style={{ fontSize: '0.7rem', color: '#a78bfa', fontWeight: 600 }}>SHAP-Style Audit</span>
          </div>

          <p style={{ fontSize: '0.78rem', color: '#94a3b8', marginBottom: '0.85rem' }}>
            Identifies the exact percentage each metric contributes to the current anomaly or health score.
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', flex: 1, justifyContent: 'center' }}>
            {(explainable_ai?.features || []).map((feat, idx) => {
              const isCrit = feat.status === 'CRITICAL';
              const isElev = feat.status === 'ELEVATED';
              const color = isCrit ? '#ef4444' : (isElev ? '#f59e0b' : '#10b981');
              return (
                <div key={idx} style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.78rem' }}>
                    <span style={{ color: '#cbd5e1', fontWeight: 600 }}>{feat.feature}</span>
                    <span style={{ color: color, fontWeight: 700 }}>{feat.weight}% ({feat.status})</span>
                  </div>
                  <div className="progress-bar-bg" style={{ height: '6px', margin: 0 }}>
                    <div 
                      style={{ 
                        height: '100%', 
                        width: `${feat.weight}%`, 
                        background: color, 
                        borderRadius: '9999px',
                        transition: 'width 0.4s ease'
                      }} 
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* 3. Interactive Causal Dependency DAG */}
        <div className="glass-card" style={{ padding: '1.25rem', display: 'flex', flexDirection: 'column' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
            <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#f8fafc', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
              <GitMerge size={17} style={{ color: '#f59e0b' }} />
              <span>Causal Dependency Graph</span>
            </h4>
            <span style={{ fontSize: '0.7rem', color: '#f59e0b', fontWeight: 600 }}>Root Cause Path</span>
          </div>

          <p style={{ fontSize: '0.78rem', color: '#94a3b8', marginBottom: '0.75rem' }}>
            Discovers the directed chain reaction of system failure from root-cause resource to application mesh.
          </p>

          <div style={{ 
            background: 'rgba(15, 23, 42, 0.65)', 
            padding: '0.75rem', 
            borderRadius: '12px', 
            border: '1px solid rgba(255, 255, 255, 0.08)',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.6rem',
            flex: 1,
            justifyContent: 'center'
          }}>
            {(causal_graph?.nodes || []).map((node) => {
              const isRoot = node.state === 'ROOT_CAUSE';
              const isDegraded = node.state === 'DEGRADED';
              const isSymptom = node.state === 'SYMPTOM';
              
              const border = isRoot 
                ? '1px solid #ef4444' 
                : (isDegraded || isSymptom ? '1px solid #f59e0b' : '1px solid rgba(255,255,255,0.08)');
              const bg = isRoot 
                ? 'rgba(239, 68, 68, 0.2)' 
                : (isDegraded || isSymptom ? 'rgba(245, 158, 11, 0.15)' : 'rgba(255,255,255,0.03)');

              return (
                <div key={node.id} style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  padding: '0.4rem 0.75rem',
                  borderRadius: '8px',
                  border: border,
                  background: bg,
                  fontSize: '0.78rem',
                  boxShadow: isRoot ? '0 0 10px rgba(239, 68, 68, 0.3)' : 'none'
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <span style={{
                      width: '7px',
                      height: '7px',
                      borderRadius: '50%',
                      background: isRoot ? '#ef4444' : (isDegraded || isSymptom ? '#f59e0b' : '#10b981')
                    }} />
                    <span style={{ fontWeight: 600, color: '#f8fafc' }}>{node.label}</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                    <span style={{ color: '#94a3b8', fontSize: '0.72rem' }}>{node.metric}</span>
                    <span style={{
                      fontSize: '0.68rem',
                      fontWeight: 700,
                      padding: '0.1rem 0.4rem',
                      borderRadius: '4px',
                      background: isRoot ? '#ef4444' : (isDegraded || isSymptom ? '#f59e0b' : 'rgba(255,255,255,0.1)'),
                      color: '#ffffff'
                    }}>
                      {node.state}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

      </div>
    </div>
  );
}
