import React from 'react';
import { History, ShieldCheck, Zap, Bell, CheckCircle2, AlertCircle } from 'lucide-react';

export default function IncidentAuditLog({ incidents, autopilotEvent }) {
  return (
    <div className="glass-card" style={{ padding: '1.25rem', height: '100%', display: 'flex', flexDirection: 'column' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h3 style={{ fontSize: '1.05rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#f8fafc' }}>
          <History size={20} style={{ color: '#00f2fe' }} />
          <span>Autopilot Incident & Remediation Audit</span>
        </h3>
        <span style={{ fontSize: '0.72rem', background: 'rgba(255,255,255,0.06)', color: '#94a3b8', padding: '0.2rem 0.6rem', borderRadius: '9999px' }}>
          Tamper-Proof Audit
        </span>
      </div>

      {autopilotEvent?.healed && (
        <div style={{
          background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.2), rgba(5, 150, 105, 0.15))',
          border: '1px solid #10b981',
          padding: '0.65rem 0.85rem',
          borderRadius: '10px',
          color: '#10b981',
          fontSize: '0.82rem',
          fontWeight: 700,
          marginBottom: '0.85rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem'
        }}>
          <Zap size={16} className="spin-icon" />
          <span>⚡ Live Autopilot Event: {autopilotEvent.action}</span>
        </div>
      )}

      {(!incidents || incidents.length === 0) ? (
        <div style={{ padding: '2rem 1rem', textAlign: 'center', color: '#64748b', fontSize: '0.85rem' }}>
          No recent incidents. System operating within nominal parameters.
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', overflowY: 'auto', maxHeight: '230px' }}>
          {incidents.map((inc) => {
            const isAuto = inc.type === 'AUTONOMOUS_HEAL';
            return (
              <div 
                key={inc.id}
                style={{
                  background: 'rgba(255, 255, 255, 0.02)',
                  border: isAuto ? '1px solid rgba(16, 185, 129, 0.25)' : '1px solid rgba(255, 255, 255, 0.06)',
                  borderRadius: '10px',
                  padding: '0.6rem 0.85rem',
                  fontSize: '0.8rem'
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.25rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    {isAuto ? (
                      <span style={{ fontSize: '0.68rem', fontWeight: 700, background: 'rgba(16, 185, 129, 0.2)', color: '#10b981', padding: '0.1rem 0.4rem', borderRadius: '4px' }}>
                        AUTOPILOT
                      </span>
                    ) : (
                      <span style={{ fontSize: '0.68rem', fontWeight: 700, background: 'rgba(0, 242, 254, 0.2)', color: '#00f2fe', padding: '0.1rem 0.4rem', borderRadius: '4px' }}>
                        MANUAL
                      </span>
                    )}
                    <span style={{ fontWeight: 600, color: '#f8fafc' }}>{inc.issue}</span>
                  </div>
                  <span style={{ fontSize: '0.7rem', color: '#64748b' }}>{inc.timestamp}</span>
                </div>

                <div style={{ color: '#cbd5e1', fontSize: '0.75rem', marginBottom: '0.2rem' }}>
                  {inc.action}
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: '#94a3b8' }}>
                  <span>Node: {inc.node_name}</span>
                  <span style={{ color: '#10b981', fontWeight: 600 }}>{inc.impact}</span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
