import React from 'react';
import { Activity, AlertTriangle, CheckCircle, Info } from 'lucide-react';

const HorizontalRangeBar = ({ value, min, max, status }) => {
    // If no range data, show a simple placeholder
    if (min === null || max === null || min === undefined || max === undefined) {
        return (
            <div style={{ height: '8px', background: '#f1f5f9', borderRadius: '4px', marginTop: '1rem', width: '100%' }} />
        );
    }

    const visualMin = min * 0.7;
    const visualMax = max * 1.3;
    const totalRange = visualMax - visualMin;

    const normalLeftPct = ((min - visualMin) / totalRange) * 100;
    const normalWidthPct = ((max - min) / totalRange) * 100;

    let markerPct = ((value - visualMin) / totalRange) * 100;
    markerPct = Math.max(0, Math.min(100, markerPct));

    // Determine Marker Color
    let markerColor = '#ef4444'; // Default Red (High/Low)
    const s = (status || '').toLowerCase();
    if (s === 'normal' || s === 'optimal') markerColor = '#16a34a';
    else if (s === 'uncertain' || s === 'attention') markerColor = '#f59e0b';

    return (
        <div style={{ width: '100%', marginTop: '1rem' }}>
            {/* Legend Text */}
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.7rem', color: '#94a3b8', marginBottom: '4px' }}>
                <span>Low</span>
                <span style={{ color: '#16a34a' }}>Normal</span>
                <span>High</span>
            </div>

            {/* Bar & Marker Container */}
            <div style={{ position: 'relative', height: '12px', display: 'flex', alignItems: 'center' }}>
                {/* Track */}
                <div style={{
                    position: 'absolute',
                    left: 0, right: 0,
                    height: '8px',
                    background: '#D32F2F', // Solid Red (Left/Right zones)
                    borderRadius: '4px',
                    overflow: 'hidden'
                }}>
                    {/* Normal Band */}
                    <div style={{
                        position: 'absolute',
                        left: `${normalLeftPct}%`,
                        width: `${normalWidthPct}%`,
                        height: '100%',
                        background: '#2E7D32' // Solid Green (Normal zone)
                    }} />
                </div>

                {/* Circular Marker */}
                <div style={{
                    position: 'absolute',
                    left: `calc(${markerPct}% - 6px)`, // Center 12px thumb
                    width: '12px',
                    height: '12px',
                    borderRadius: '50%',
                    background: markerColor,
                    border: '2px solid #fff',
                    boxShadow: '0 2px 4px rgba(0,0,0,0.25)',
                    zIndex: 10,
                    transition: 'left 0.5s ease'
                }} />
            </div>
        </div>
    );
};

const VisualCard = ({ item }) => {
    const { name, value, unit, range_min, range_max, status } = item;

    // Severity Logic
    let severity = 'normal';
    if (status === 'High' || status === 'Low') severity = 'critical';
    else if (status === 'Uncertain') severity = 'not_assessed';

    // Styles Map
    const styles = {
        normal: {
            headerBg: '#dcfce7', // Green-100
            textColor: '#14532d', // Green-900
            icon: CheckCircle,
            label: 'OPTIMAL'
        },
        attention: { // Kept for other generic 'Attention' states if any exist
            headerBg: '#fef9c3', // Yellow-100
            textColor: '#713f12', // Yellow-900
            icon: Info,
            label: 'ATTENTION'
        },
        critical: {
            headerBg: '#fee2e2', // Red-100
            textColor: '#7f1d1d', // Red-900
            icon: AlertTriangle,
            label: status.toUpperCase() // "HIGH" or "LOW" mostly
        },
        not_assessed: {
            headerBg: '#f1f5f9', // Slate-100
            textColor: '#64748b', // Slate-500
            icon: Info,
            label: 'NOT ASSESSED'
        }
    };

    const s = styles[severity];
    const Icon = s.icon;
    const label = (severity === 'critical') ? status.toUpperCase() : s.label;

    return (
        <div className="card hover-lift" style={{
            padding: 0,
            borderRadius: '16px',
            overflow: 'hidden',
            background: '#fff',
            border: '1px solid var(--border)',
            boxShadow: 'var(--shadow-sm)',
            display: 'flex',
            flexDirection: 'column'
        }}>
            {/* Solid Header */}
            <div style={{
                background: s.headerBg,
                padding: '0.6rem 1rem',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                color: s.textColor
            }}>
                <div style={{ fontWeight: '700', fontSize: '0.75rem', letterSpacing: '0.05em', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <Icon size={14} strokeWidth={2.5} />
                    {label}
                </div>
            </div>

            {/* Card Body */}
            <div style={{ padding: '1.2rem', flex: 1, display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                <h4 style={{
                    fontSize: '0.95rem',
                    fontWeight: '700',
                    color: 'var(--text-main)',
                    margin: 0,
                    lineHeight: '1.3'
                }} title={name}>
                    {name}
                </h4>

                <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.4rem', marginTop: 'auto' }}>
                    <span style={{ fontSize: '1.4rem', fontWeight: '800', color: 'var(--text-main)' }}>
                        {status === 'Uncertain' && (value === 0.0 || value === null) ? "?" : value}
                    </span>
                    <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>{unit}</span>
                </div>

                <div style={{ fontSize: '0.75rem', color: '#94a3b8' }}>
                    Range: {range_min !== undefined && range_min !== null ? `${range_min} - ${range_max}` : (status === 'Uncertain' ? 'Not Applicable' : 'N/A')}
                </div>

                {status === 'Uncertain' && (
                    <div style={{ fontSize: '0.7rem', color: '#94a3b8', fontStyle: 'italic', marginTop: '0.5rem', lineHeight: '1.3' }}>
                        Reported in a non-standard unit format; automatic evaluation not applied.
                    </div>
                )}

                {/* Horizontal Range Visualization - Only if we have valid ranges */}
                {(range_min !== null && range_max !== null && range_min !== undefined) && (
                    <HorizontalRangeBar value={value} min={range_min} max={range_max} status={status} />
                )}
            </div>
        </div>
    );
};

const BiomarkerVisualOverview = ({ biomarkers }) => {
    if (!biomarkers || biomarkers.length === 0) return null;

    return (
        <div style={{ marginBottom: '4rem' }}>
            <h2 style={{ fontSize: '1.4rem', fontWeight: '800', marginBottom: '1.5rem', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Activity size={24} color="var(--primary)" /> Biomarker Visual Overview
            </h2>

            <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', // Slightly wider for horizontal layout
                gap: '1.5rem'
            }}>
                {biomarkers.map((b, i) => (
                    <VisualCard key={i} item={b} />
                ))}
            </div>
        </div>
    );
};

export default BiomarkerVisualOverview;
