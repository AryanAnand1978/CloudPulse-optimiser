import React from 'react';
import { Cpu, HardDrive, Database, Wifi } from 'lucide-react';

export default function MetricCards({ telemetry }) {
  if (!telemetry) return null;

  const { cpu, memory, disk, network } = telemetry;

  const getBarColor = (percent) => {
    if (percent >= 88) return 'rose';
    if (percent >= 75) return 'amber';
    return 'cyan';
  };

  return (
    <div className="metrics-grid">
      {/* 1. CPU Card */}
      <div className="glass-card">
        <div className="metric-header">
          <div className="metric-title">
            <Cpu size={18} style={{ color: '#00f2fe' }} />
            <span>CPU Compute Load</span>
          </div>
          <span style={{ fontSize: '0.8rem', color: '#94a3b8', fontWeight: 600 }}>
            {cpu.core_count} Cores
          </span>
        </div>

        <div className="metric-value-group">
          <span className="metric-number">{cpu.total_percent}%</span>
          <span style={{ fontSize: '0.8rem', color: '#64748b' }}>Capacity</span>
        </div>

        <div className="progress-bar-bg">
          <div 
            className={`progress-bar-fill ${getBarColor(cpu.total_percent)}`}
            style={{ width: `${cpu.total_percent}%` }}
          />
        </div>

        <div className="metric-subtext">
          <span>Core Avg: {(cpu.total_percent / cpu.core_count).toFixed(1)}%</span>
          <span>Max Core: {Math.max(...(cpu.cores || [cpu.total_percent])).toFixed(1)}%</span>
        </div>
      </div>

      {/* 2. Memory Card */}
      <div className="glass-card">
        <div className="metric-header">
          <div className="metric-title">
            <HardDrive size={18} style={{ color: '#8b5cf6' }} />
            <span>Memory Allocation</span>
          </div>
          <span style={{ fontSize: '0.8rem', color: '#94a3b8', fontWeight: 600 }}>
            {memory.used_mb} / {memory.total_mb} MB
          </span>
        </div>

        <div className="metric-value-group">
          <span className="metric-number">{memory.percent}%</span>
          <span style={{ fontSize: '0.8rem', color: '#64748b' }}>
            {memory.available_mb} MB free
          </span>
        </div>

        <div className="progress-bar-bg">
          <div 
            className="progress-bar-fill purple"
            style={{ width: `${memory.percent}%` }}
          />
        </div>

        <div className="metric-subtext">
          <span>Used: {(memory.used_mb / 1024).toFixed(2)} GB</span>
          <span>Total: {(memory.total_mb / 1024).toFixed(2)} GB</span>
        </div>
      </div>

      {/* 3. Storage Card */}
      <div className="glass-card">
        <div className="metric-header">
          <div className="metric-title">
            <Database size={18} style={{ color: '#f59e0b' }} />
            <span>Storage & Disk I/O</span>
          </div>
          <span style={{ fontSize: '0.8rem', color: '#94a3b8', fontWeight: 600 }}>
            {disk.used_gb} / {disk.total_gb} GB
          </span>
        </div>

        <div className="metric-value-group">
          <span className="metric-number">{disk.percent}%</span>
          <span style={{ fontSize: '0.8rem', color: '#64748b' }}>
            {disk.free_gb} GB free
          </span>
        </div>

        <div className="progress-bar-bg">
          <div 
            className="progress-bar-fill amber"
            style={{ width: `${disk.percent}%` }}
          />
        </div>

        <div className="metric-subtext">
          <span>R: {disk.read_speed_mbps} MB/s</span>
          <span>W: {disk.write_speed_mbps} MB/s</span>
        </div>
      </div>

      {/* 4. Network Card */}
      <div className="glass-card">
        <div className="metric-header">
          <div className="metric-title">
            <Wifi size={18} style={{ color: '#10b981' }} />
            <span>Network Interface</span>
          </div>
          <span style={{ fontSize: '0.8rem', color: '#94a3b8', fontWeight: 600 }}>
            Active
          </span>
        </div>

        <div className="metric-value-group">
          <span className="metric-number">
            {(network.recv_speed_mbps + network.send_speed_mbps).toFixed(1)}
          </span>
          <span style={{ fontSize: '0.8rem', color: '#64748b' }}>MB/s Total</span>
        </div>

        <div className="progress-bar-bg">
          <div 
            className="progress-bar-fill emerald"
            style={{ width: `${Math.min(100, (network.recv_speed_mbps + network.send_speed_mbps) * 4)}%` }}
          />
        </div>

        <div className="metric-subtext">
          <span>↓ {network.recv_speed_mbps} MB/s</span>
          <span>↑ {network.send_speed_mbps} MB/s</span>
        </div>
      </div>
    </div>
  );
}
