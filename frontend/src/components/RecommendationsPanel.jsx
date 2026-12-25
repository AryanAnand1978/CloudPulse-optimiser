import React, { useState } from 'react';
import { Lightbulb, Wrench, CheckCircle2, ArrowRight, ChevronDown, ChevronUp, X } from 'lucide-react';

const fmtIdle = (s) => {
  if (!s || s < 1) return 'active';
  if (s < 60) return `${Math.round(s)}s idle`;
  return `${(s / 60).toFixed(1)} min idle`;
};

export default function RecommendationsPanel({ recommendations, onExecuteFix, onCloseTabs }) {
  const [executedIds, setExecutedIds] = useState([]);
  const [loadingId, setLoadingId] = useState(null);
  const [expandedId, setExpandedId] = useState(null);
  const [selectedTabs, setSelectedTabs] = useState({}); // recId -> Set(pid)

  const handleFix = async (rec) => {
    setLoadingId(rec.id);
    await onExecuteFix(rec);
    setLoadingId(null);
    setExecutedIds((prev) => [...prev, rec.id]);
  };

  const toggleTab = (recId, pid) => {
    setSelectedTabs((prev) => {
      const current = new Set(prev[recId] || []);
      if (current.has(pid)) current.delete(pid);
      else current.add(pid);
      return { ...prev, [recId]: current };
    });
  };

  const selectAllTabs = (rec) => {
    setSelectedTabs((prev) => {
      const current = prev[rec.id];
      const allPids = rec.tabs.map((t) => t.pid);
      const allSelected = current && current.size === allPids.length;
      return { ...prev, [rec.id]: allSelected ? new Set() : new Set(allPids) };
    });
  };

  const handleCloseSelected = async (rec) => {
    const pids = Array.from(selectedTabs[rec.id] || []);
    if (pids.length === 0) return;
    setLoadingId(rec.id);
    await onCloseTabs(pids, rec.target_process);
    setLoadingId(null);
    setSelectedTabs((prev) => ({ ...prev, [rec.id]: new Set() }));
  };

  if (!recommendations || recommendations.length === 0) {
    return (
      <div className="glass-card" style={{ padding: '1.25rem' }}>
        <h3 style={{ fontSize: '1.05rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
          <Lightbulb size={20} style={{ color: '#10b981' }} />
          <span>Optimization Advisory</span>
        </h3>
        <div style={{ background: 'rgba(16, 185, 129, 0.08)', padding: '1rem', borderRadius: '12px', color: '#10b981', fontSize: '0.88rem', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
          <CheckCircle2 size={20} />
          <span>All system parameters optimal. No active remediation required.</span>
        </div>
      </div>
    );
  }

  return (
    <div className="glass-card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
        <h3 style={{ fontSize: '1.05rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Lightbulb size={20} style={{ color: '#f59e0b' }} />
          <span>Optimization Advisory & Prescriptive Fixes</span>
        </h3>
        <span style={{ fontSize: '0.75rem', background: 'rgba(245, 158, 11, 0.15)', color: '#f59e0b', padding: '0.2rem 0.6rem', borderRadius: '9999px', fontWeight: 600 }}>
          {recommendations.length} Actionable Items
        </span>
      </div>

      <div>
        {recommendations.map((rec) => {
          const isDone = executedIds.includes(rec.id);
          const isLoading = loadingId === rec.id;

          const hasTabs = Array.isArray(rec.tabs) && rec.tabs.length > 0;
          const isExpanded = expandedId === rec.id;
          const selected = selectedTabs[rec.id] || new Set();

          return (
            <div key={rec.id} className="rec-card">
              <div className="rec-title">
                <Wrench size={16} style={{ color: '#00f2fe' }} />
                <span>{rec.title}</span>
              </div>

              <div className="rec-desc">
                {rec.description} Target: <strong style={{ color: '#f8fafc' }}>{rec.target_process}</strong>
              </div>

              <div style={{ fontSize: '0.78rem', color: '#10b981', marginBottom: '0.85rem', fontWeight: 600 }}>
                ⚡ Expected Impact: {rec.impact}
              </div>

              {hasTabs && (
                <div style={{ marginBottom: '0.85rem' }}>
                  <button
                    onClick={() => setExpandedId(isExpanded ? null : rec.id)}
                    style={{
                      display: 'flex', alignItems: 'center', gap: '0.4rem',
                      background: 'rgba(0, 242, 254, 0.08)', border: '1px solid rgba(0, 242, 254, 0.2)',
                      color: '#00f2fe', borderRadius: '8px', padding: '0.45rem 0.75rem',
                      fontSize: '0.8rem', fontWeight: 600, cursor: 'pointer', width: '100%',
                      justifyContent: 'space-between'
                    }}
                  >
                    <span>{isExpanded ? 'Hide' : 'Review'} {rec.tabs.length} closeable tabs · ranked by RAM</span>
                    {isExpanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                  </button>

                  {isExpanded && (
                    <div style={{ marginTop: '0.6rem', border: '1px solid rgba(148, 163, 184, 0.15)', borderRadius: '8px', overflow: 'hidden' }}>
                      <div
                        onClick={() => selectAllTabs(rec)}
                        style={{
                          display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                          padding: '0.45rem 0.7rem', background: 'rgba(148, 163, 184, 0.08)',
                          fontSize: '0.72rem', color: '#94a3b8', cursor: 'pointer', fontWeight: 600,
                          textTransform: 'uppercase', letterSpacing: '0.03em'
                        }}
                      >
                        <span>All closeable tabs · ranked by RAM</span>
                        <span>{selected.size === rec.tabs.length ? 'Deselect all' : 'Select all'}</span>
                      </div>
                      {rec.tabs.map((tab) => {
                        const checked = selected.has(tab.pid);
                        return (
                          <label
                            key={tab.pid}
                            style={{
                              display: 'flex', alignItems: 'center', gap: '0.6rem',
                              padding: '0.5rem 0.7rem', cursor: 'pointer',
                              borderTop: '1px solid rgba(148, 163, 184, 0.1)',
                              background: checked ? 'rgba(239, 68, 68, 0.08)' : 'transparent'
                            }}
                          >
                            <input
                              type="checkbox"
                              checked={checked}
                              onChange={() => toggleTab(rec.id, tab.pid)}
                              style={{ accentColor: '#ef4444', width: '15px', height: '15px' }}
                            />
                            <span style={{ width: '24px', fontSize: '0.72rem', color: '#64748b', fontWeight: 700 }}>
                              #{tab.rank ?? 0}
                            </span>
                            <span style={{ flex: 1, fontSize: '0.8rem', color: '#f8fafc' }}>
                              {tab.name} <span style={{ color: '#64748b' }}>· PID {tab.pid}</span>
                            </span>
                            <span style={{ fontSize: '0.7rem', color: '#94a3b8', width: '70px', textAlign: 'right' }}>
                              {tab.cpu_percent ?? 0}% CPU
                            </span>
                            <span style={{ fontSize: '0.72rem', color: '#94a3b8', width: '68px', textAlign: 'right' }}>
                              {fmtIdle(tab.idle_seconds)}
                            </span>
                            <span style={{ fontSize: '0.78rem', fontWeight: 700, color: '#8b5cf6', width: '72px', textAlign: 'right' }}>
                              {Number(tab.memory_mb || 0).toFixed(0)} MB
                            </span>
                          </label>
                        );
                      })}
                    </div>
                  )}

                  {isExpanded && (
                    <button
                      onClick={() => handleCloseSelected(rec)}
                      disabled={selected.size === 0 || isLoading}
                      className="btn-action"
                      style={{
                        marginTop: '0.6rem',
                        ...(selected.size === 0 ? { opacity: 0.5, cursor: 'not-allowed' } : {})
                      }}
                    >
                      {isLoading ? (
                        <span>Closing tabs...</span>
                      ) : (
                        <>
                          <X size={14} />
                          <span>Close {selected.size} selected tab{selected.size === 1 ? '' : 's'}</span>
                        </>
                      )}
                    </button>
                  )}
                </div>
              )}

              {!hasTabs && (
                <button
                  onClick={() => handleFix(rec)}
                  disabled={isDone || isLoading}
                  className="btn-action"
                  style={isDone ? { background: 'rgba(16, 185, 129, 0.2)', color: '#10b981', cursor: 'default' } : {}}
                >
                  {isLoading ? (
                    <span>Executing Recipe...</span>
                  ) : isDone ? (
                    <>
                      <CheckCircle2 size={14} />
                      <span>Applied Successfully</span>
                    </>
                  ) : (
                    <>
                      <span>1-Click Fix: {rec.action}</span>
                      <ArrowRight size={14} />
                    </>
                  )}
                </button>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
