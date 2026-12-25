import React, { useState } from 'react';
import { ListFilter, AppWindow, XCircle, CheckCircle2, Clock } from 'lucide-react';

export default function ProcessTable({ processes, topApplications, onTerminateProcess, onCloseApplication }) {
  const [activeTab, setActiveTab] = useState('apps'); // 'apps' | 'processes'
  const [terminatingPids, setTerminatingPids] = useState([]);

  if (!processes && !topApplications) return null;

  const handleKill = async (pid, name) => {
    setTerminatingPids((prev) => [...prev, pid]);
    await onTerminateProcess(pid, name);
  };

  const handleCloseApp = async (app) => {
    setTerminatingPids((prev) => [...prev, app.pid]);
    if (onCloseApplication) {
      await onCloseApplication({
        action_type: 'CLOSE_APPLICATION',
        target_pid: app.pid,
        target_process: app.name,
        member_pids: app.member_pids
      });
    } else {
      await onTerminateProcess(app.pid, app.name);
    }
  };

  // Filter applications: exclude core system and self backend
  const displayApps = (topApplications || []).filter(
    (a) => a.pid > 10 && !a.is_self && a.name.toLowerCase() !== 'system'
  ).slice(0, 25);

  return (
    <div className="glass-card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem', flexWrap: 'wrap', gap: '0.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          {activeTab === 'apps' ? (
            <AppWindow size={20} style={{ color: '#00f2fe' }} />
          ) : (
            <ListFilter size={20} style={{ color: '#00f2fe' }} />
          )}
          <h3 style={{ fontSize: '1.05rem', fontWeight: 700, margin: 0 }}>
            {activeTab === 'apps' ? 'Tracked Desktop Applications & Idle Watch' : 'Top Resource Consuming Processes'}
          </h3>
        </div>

        {/* Tab View Switcher */}
        <div style={{ display: 'flex', gap: '0.4rem', background: 'rgba(255, 255, 255, 0.04)', padding: '0.25rem', borderRadius: '8px', border: '1px solid var(--border-glass)' }}>
          <button
            onClick={() => setActiveTab('apps')}
            style={{
              padding: '0.35rem 0.75rem',
              borderRadius: '6px',
              border: 'none',
              background: activeTab === 'apps' ? 'rgba(0, 242, 254, 0.2)' : 'transparent',
              color: activeTab === 'apps' ? '#00f2fe' : '#94a3b8',
              fontSize: '0.78rem',
              fontWeight: 600,
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '0.35rem'
            }}
          >
            <Clock size={13} />
            <span>Desktop Apps & Idle Watch ({displayApps.length})</span>
          </button>
          <button
            onClick={() => setActiveTab('processes')}
            style={{
              padding: '0.35rem 0.75rem',
              borderRadius: '6px',
              border: 'none',
              background: activeTab === 'processes' ? 'rgba(0, 242, 254, 0.2)' : 'transparent',
              color: activeTab === 'processes' ? '#00f2fe' : '#94a3b8',
              fontSize: '0.78rem',
              fontWeight: 600,
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '0.35rem'
            }}
          >
            <ListFilter size={13} />
            <span>Raw CPU Processes ({(processes || []).length})</span>
          </button>
        </div>
      </div>

      <div className="table-container">
        {activeTab === 'apps' ? (
          /* ======================================================= */
          /* TRACKED DESKTOP APPLICATIONS (WITH IDLE TIMER TRACKING) */
          /* ======================================================= */
          <table>
            <thead>
              <tr>
                <th>Root PID</th>
                <th>Application Name</th>
                <th>Processes</th>
                <th>Total CPU %</th>
                <th>Total RAM</th>
                <th>Idle Activity Status</th>
                <th style={{ textAlign: 'center' }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {displayApps.map((app) => {
                const idleSec = app.idle_seconds || 0;
                const isIdle = idleSec >= 15;
                const idleLabel = idleSec >= 60 
                  ? `${(idleSec / 60).toFixed(1)} min idle`
                  : idleSec >= 1 
                  ? `${Math.round(idleSec)}s idle` 
                  : 'active';
                const isTerminating = terminatingPids.includes(app.pid);

                return (
                  <tr 
                    key={`app-${app.pid}-${app.name}`}
                    style={isTerminating ? { opacity: 0.4, transition: 'all 0.3s' } : {}}
                  >
                    <td className="proc-pid">{app.pid}</td>
                    <td>
                      <div className="proc-name" style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                        <span style={{ fontWeight: 600, color: app.name.toLowerCase().includes('code') ? '#38bdf8' : '#f8fafc' }}>
                          {app.name}
                        </span>
                        {app.name.toLowerCase().includes('code') && (
                          <span style={{ fontSize: '0.65rem', background: 'rgba(56, 189, 248, 0.15)', color: '#38bdf8', padding: '0.1rem 0.4rem', borderRadius: '4px' }}>
                            VS Code
                          </span>
                        )}
                      </div>
                    </td>
                    <td>
                      <span style={{ fontSize: '0.75rem', color: '#94a3b8' }}>
                        {app.process_count} process{app.process_count > 1 ? 'es' : ''}
                      </span>
                    </td>
                    <td>
                      <span style={{ fontWeight: 600, color: '#f8fafc' }}>
                        {app.cpu_percent}%
                      </span>
                    </td>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                        <span style={{ fontWeight: 700, color: app.memory_mb >= 800 ? '#8b5cf6' : '#f8fafc', width: '65px' }}>
                          {app.memory_mb} MB
                        </span>
                        <div className="progress-bar-bg" style={{ width: '70px', height: '6px', margin: 0 }}>
                          <div 
                            className="progress-bar-fill purple"
                            style={{ width: `${Math.min(100, (app.memory_mb / 4000) * 100)}%` }}
                          />
                        </div>
                      </div>
                    </td>
                    <td>
                      <span style={{
                        fontSize: '0.75rem',
                        padding: '0.2rem 0.55rem',
                        borderRadius: '6px',
                        background: isIdle ? 'rgba(245, 158, 11, 0.18)' : 'rgba(16, 185, 129, 0.15)',
                        color: isIdle ? '#f59e0b' : '#10b981',
                        border: isIdle ? '1px solid rgba(245, 158, 11, 0.35)' : '1px solid rgba(16, 185, 129, 0.25)',
                        fontWeight: 600,
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '0.35rem'
                      }}>
                        {isIdle && <Clock size={12} />}
                        <span>{idleLabel}</span>
                      </span>
                    </td>
                    <td style={{ textAlign: 'center' }}>
                      <button
                        onClick={() => handleCloseApp(app)}
                        disabled={isTerminating || app.is_self}
                        title={`Close application ${app.name}`}
                        style={{
                          background: 'rgba(239, 68, 68, 0.1)',
                          border: '1px solid rgba(239, 68, 68, 0.25)',
                          color: '#ef4444',
                          cursor: (isTerminating || app.is_self) ? 'default' : 'pointer',
                          padding: '0.3rem 0.65rem',
                          borderRadius: '6px',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '0.3rem',
                          fontSize: '0.75rem',
                          fontWeight: '600'
                        }}
                      >
                        {isTerminating ? (
                          <CheckCircle2 size={13} style={{ color: '#ef4444' }} />
                        ) : (
                          <XCircle size={13} />
                        )}
                        <span>{isTerminating ? 'Closing...' : 'Close App'}</span>
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        ) : (
          /* ======================================================= */
          /* RAW CPU PROCESSES VIEW                                  */
          /* ======================================================= */
          <table>
            <thead>
              <tr>
                <th>PID</th>
                <th>Process Name</th>
                <th>CPU %</th>
                <th>RAM Usage</th>
                <th>Activity</th>
                <th>Role</th>
                <th>Status</th>
                <th style={{ textAlign: 'center' }}>Terminate</th>
              </tr>
            </thead>
            <tbody>
              {(processes || []).map((proc) => {
                const isHeavyCPU = proc.cpu_percent >= 30;
                const isHeavyRAM = proc.memory_mb >= 1000;
                const isTerminating = terminatingPids.includes(proc.pid);
                const idleSec = proc.idle_seconds || 0;
                const idleLabel = idleSec >= 60 ? `${(idleSec / 60).toFixed(1)} min idle`
                  : idleSec >= 1 ? `${Math.round(idleSec)}s idle` : 'active';
                const isProtected = proc.is_self;
                const isBrowserHelper = proc.browser_type && !['renderer', 'synthetic'].includes(proc.browser_type);
                const isChildProcess = !proc.browser_type && proc.application_is_root === false;
                const directKillDisabled = isTerminating || isProtected || isBrowserHelper || isChildProcess;

                return (
                  <tr 
                    key={`${proc.pid}-${proc.name}`}
                    style={isTerminating ? { opacity: 0.4, transition: 'all 0.3s' } : {}}
                  >
                    <td className="proc-pid">{proc.pid}</td>
                    <td>
                      <div className="proc-name">
                        {proc.name}
                        {proc.browser_type && proc.browser_type !== 'main' && (
                          <span style={{ marginLeft: '0.45rem', fontSize: '0.65rem', color: '#00f2fe', textTransform: 'uppercase' }}>
                            {proc.browser_type}
                          </span>
                        )}
                      </div>
                    </td>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                        <span style={{ fontWeight: 700, color: isHeavyCPU ? '#ef4444' : '#f8fafc', width: '45px' }}>
                          {proc.cpu_percent}%
                        </span>
                        <div className="progress-bar-bg" style={{ width: '80px', height: '6px', margin: 0 }}>
                          <div 
                            className={`progress-bar-fill ${isHeavyCPU ? 'rose' : 'cyan'}`}
                            style={{ width: `${Math.min(100, proc.cpu_percent)}%` }}
                          />
                        </div>
                      </div>
                    </td>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                        <span style={{ fontWeight: 700, color: isHeavyRAM ? '#8b5cf6' : '#f8fafc', width: '60px' }}>
                          {proc.memory_mb} MB
                        </span>
                        <div className="progress-bar-bg" style={{ width: '80px', height: '6px', margin: 0 }}>
                          <div 
                            className="progress-bar-fill purple"
                            style={{ width: `${Math.min(100, proc.memory_percent * 4)}%` }}
                          />
                        </div>
                      </div>
                    </td>
                    <td>
                      <span style={{
                        fontSize: '0.75rem',
                        padding: '0.15rem 0.5rem',
                        borderRadius: '4px',
                        background: idleSec >= 30 ? 'rgba(245, 158, 11, 0.15)' : 'rgba(16, 185, 129, 0.15)',
                        color: idleSec >= 30 ? '#f59e0b' : '#10b981',
                        fontWeight: 600
                      }}>
                        {idleLabel}
                      </span>
                    </td>
                    <td>
                      <span style={{
                        fontSize: '0.72rem',
                        color: proc.browser_type ? '#00f2fe' : '#64748b',
                        textTransform: 'uppercase',
                        fontWeight: 700
                      }}>
                        {proc.browser_type || (proc.application_is_root === false ? 'child' : 'app root')}
                      </span>
                    </td>
                    <td>
                      <span style={{ 
                        fontSize: '0.75rem', 
                        padding: '0.15rem 0.5rem', 
                        borderRadius: '4px', 
                        background: isTerminating ? 'rgba(239, 68, 68, 0.2)' : 'rgba(16, 185, 129, 0.15)', 
                        color: isTerminating ? '#ef4444' : '#10b981', 
                        textTransform: 'uppercase',
                        fontWeight: 600
                      }}>
                        {isTerminating ? 'Terminating...' : proc.status}
                      </span>
                    </td>
                    <td style={{ textAlign: 'center' }}>
                      <button
                        onClick={() => handleKill(proc.pid, proc.name)}
                        disabled={directKillDisabled}
                        title={isProtected ? 'Backend process is protected' : isBrowserHelper ? 'Browser helper is protected; use the tab selector' : isChildProcess ? 'Child process is protected; close the application from its recommendation' : `Terminate PID ${proc.pid}`}
                        style={{
                          background: 'rgba(239, 68, 68, 0.1)',
                          border: '1px solid rgba(239, 68, 68, 0.25)',
                          color: '#ef4444',
                          cursor: directKillDisabled ? 'default' : 'pointer',
                          padding: '0.3rem 0.6rem',
                          borderRadius: '6px',
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '0.3rem',
                          fontSize: '0.75rem',
                          fontWeight: '600',
                          transition: 'all 0.2s ease'
                        }}
                      >
                        {isTerminating ? (
                          <CheckCircle2 size={14} style={{ color: '#ef4444' }} />
                        ) : (
                          <XCircle size={14} />
                        )}
                        <span>{isProtected || isBrowserHelper || isChildProcess ? 'Protected' : isTerminating ? 'Killed' : 'Kill'}</span>
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
