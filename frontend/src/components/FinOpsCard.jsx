import React from 'react';
import { DollarSign, TrendingDown, ArrowDownRight, CheckCircle2, AlertTriangle, ShieldCheck } from 'lucide-react';

export default function FinOpsCard({ finops }) {
  if (!finops) return null;

  const {
    current_tier,
    estimated_monthly_bill,
    wasted_monthly_spend,
    recommended_tier,
    monthly_savings_potential,
    sizing_action,
    recommendation_reason
  } = finops;

  const hasSavings = monthly_savings_potential > 0;

  return (
    <div className="glass-card" style={{ padding: '1.25rem', height: '100%', display: 'flex', flexDirection: 'column' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
        <h3 style={{ fontSize: '1.05rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#f8fafc' }}>
          <DollarSign size={20} style={{ color: '#10b981' }} />
          <span>FinOps Cloud Cost Optimization</span>
        </h3>
        <span style={{ 
          fontSize: '0.72rem', 
          background: hasSavings ? 'rgba(16, 185, 129, 0.15)' : 'rgba(0, 242, 254, 0.1)', 
          color: hasSavings ? '#10b981' : '#00f2fe', 
          padding: '0.2rem 0.6rem', 
          borderRadius: '9999px', 
          fontWeight: 600,
          border: hasSavings ? '1px solid rgba(16, 185, 129, 0.3)' : '1px solid rgba(0, 242, 254, 0.3)'
        }}>
          {hasSavings ? 'Right-Sizing ROI Available' : 'Optimal Footprint'}
        </span>
      </div>

      {/* Monthly Spend & Wasted Dollars Row */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', marginBottom: '1.25rem' }}>
        <div style={{ background: 'rgba(255, 255, 255, 0.03)', padding: '0.85rem', borderRadius: '12px', border: '1px solid var(--border-glass)' }}>
          <div style={{ fontSize: '0.75rem', color: '#94a3b8', marginBottom: '0.3rem' }}>
            Current Tier & Estimated Bill
          </div>
          <div style={{ fontSize: '1.15rem', fontWeight: 800, color: '#f8fafc' }}>
            ${estimated_monthly_bill.toFixed(2)}<span style={{ fontSize: '0.75rem', color: '#64748b' }}>/mo</span>
          </div>
          <div style={{ fontSize: '0.72rem', color: '#00f2fe', marginTop: '0.2rem', fontWeight: 500 }}>
            {current_tier}
          </div>
        </div>

        <div style={{ background: 'rgba(255, 255, 255, 0.03)', padding: '0.85rem', borderRadius: '12px', border: '1px solid var(--border-glass)' }}>
          <div style={{ fontSize: '0.75rem', color: '#94a3b8', marginBottom: '0.3rem' }}>
            Idle Wasted Spend
          </div>
          <div style={{ fontSize: '1.15rem', fontWeight: 800, color: hasSavings ? '#ef4444' : '#10b981' }}>
            ${wasted_monthly_spend.toFixed(2)}<span style={{ fontSize: '0.75rem', color: '#64748b' }}>/mo</span>
          </div>
          <div style={{ fontSize: '0.72rem', color: hasSavings ? '#fca5a5' : '#86efac', marginTop: '0.2rem', fontWeight: 500 }}>
            {hasSavings ? 'Unallocated capacity overhead' : 'Headroom operating within target'}
          </div>
        </div>
      </div>

      {/* Right-Sizing Prescriptive Recommendation Box */}
      <div style={{ 
        background: hasSavings ? 'rgba(16, 185, 129, 0.08)' : 'rgba(255, 255, 255, 0.02)', 
        border: hasSavings ? '1px solid rgba(16, 185, 129, 0.25)' : '1px solid rgba(255, 255, 255, 0.08)',
        borderRadius: '12px', 
        padding: '0.85rem 1rem',
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between'
      }}>
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
            <span style={{ fontSize: '0.8rem', fontWeight: 700, color: hasSavings ? '#10b981' : '#cbd5e1' }}>
              Recommendation: {recommended_tier}
            </span>
            {hasSavings && (
              <span style={{ 
                fontSize: '0.75rem', 
                fontWeight: 800, 
                color: '#10b981', 
                display: 'flex', 
                alignItems: 'center', 
                gap: '0.2rem' 
              }}>
                <TrendingDown size={14} />
                Save ${monthly_savings_potential.toFixed(2)}/mo
              </span>
            )}
          </div>
          <p style={{ fontSize: '0.78rem', color: '#94a3b8', lineHeight: 1.4, margin: 0 }}>
            {recommendation_reason}
          </p>
        </div>

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '0.75rem', paddingTop: '0.6rem', borderTop: '1px solid rgba(255, 255, 255, 0.05)' }}>
          <span style={{ fontSize: '0.72rem', color: '#64748b' }}>Action Policy: {sizing_action}</span>
          <span style={{ fontSize: '0.72rem', color: '#10b981', fontWeight: 600 }}>Zero Performance Penalty</span>
        </div>
      </div>
    </div>
  );
}
