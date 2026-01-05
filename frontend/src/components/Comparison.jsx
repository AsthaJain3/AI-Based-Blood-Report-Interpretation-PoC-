import React from 'react';
import { History, TrendingUp, TrendingDown, Minus, ArrowRight, CheckCircle, AlertTriangle, Info, XCircle, ChevronDown } from 'lucide-react';

const Comparison = ({ comparisonText }) => {
    // 1. Check for "No previous report"
    const isNoReport = !comparisonText || comparisonText.includes("No previous report found");

    // 2. Check for "No significant changes" (Stable)
    const isStable = comparisonText && comparisonText.includes("No significant changes");

    // 3. Parse Changes if any
    let changes = [];
    if (!isNoReport && !isStable && comparisonText) {
        changes = comparisonText.replace('Changes: ', '').split(', ').filter(c => c.trim().length > 0);
    }

    // Styles
    const cardStyle = {
        marginTop: '2rem',
        padding: '1.5rem',
        borderRadius: '16px',
        border: '1px solid var(--border)',
        background: '#fff',
        boxShadow: 'var(--shadow-sm)'
    };

    const headerContainer = {
        marginBottom: '1rem'
    };

    const titleStyle = {
        fontSize: '1.1rem',
        fontWeight: '700',
        color: 'var(--text-main)',
        display: 'flex',
        alignItems: 'center',
        gap: '0.6rem'
    };

    const subTitleStyle = {
        fontSize: '0.85rem',
        color: 'var(--text-muted)',
        marginTop: '0.2rem',
        marginLeft: '1.8rem' // Align with text start
    };

    const [openIndex, setOpenIndex] = React.useState(null);

    if (isNoReport) {
        return (
            <div className="card" style={cardStyle}>
                <div style={headerContainer}>
                    <div style={titleStyle}>
                        <div style={{ padding: '0.5rem', background: '#f1f5f9', borderRadius: '50%' }}>
                            <History size={18} color="#64748b" />
                        </div>
                        Previous Report Comparison
                    </div>
                    <div style={subTitleStyle}>Changes since last uploaded report</div>
                </div>

                <div style={{
                    background: '#f8fafc',
                    borderRadius: '12px',
                    padding: '1.5rem',
                    textAlign: 'center',
                    border: '1px dashed #cbd5e1'
                }}>
                    <p style={{ margin: 0, fontSize: '0.9rem', color: '#64748b', lineHeight: '1.5' }}>
                        Start building your health history. Upload another report in the future to track trends, spot changes, and monitor biomarker patterns over time.
                    </p>
                </div>
            </div>
        );
    }

    return (
        <div className="card" style={cardStyle}>
            <div style={headerContainer}>
                <div style={titleStyle}>
                    <div style={{ padding: '0.5rem', background: '#eff6ff', borderRadius: '50%' }}>
                        <History size={18} color="#3b82f6" />
                    </div>
                    Previous Report Comparison
                </div>
                <div style={subTitleStyle}>Changes since last uploaded report</div>
            </div>

            {/* Content Area */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>

                {/* Summary Stats */}
                <div style={{
                    padding: '1rem',
                    background: '#f8fafc',
                    borderRadius: '12px',
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'center',
                    gap: '0.5rem'
                }}>
                    <div style={{ fontSize: '0.8rem', color: '#64748b', fontWeight: '600', textTransform: 'uppercase' }}>
                        VS Last Report
                    </div>
                    <div style={{ fontSize: '1.4rem', fontWeight: '800', color: 'var(--text-main)' }}>
                        {isStable ? "Stable" : `${changes.length} Changes`}
                    </div>
                    <div style={{ fontSize: '0.85rem', color: isStable ? '#16a34a' : '#f59e0b', fontWeight: '500' }}>
                        {isStable ? "Consistent with previous" : "deviations detected"}
                    </div>
                </div>

                {/* Change Chips */}
                {!isStable && (
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.8rem', alignContent: 'center' }}>
                        {changes.map((changeStr, idx) => {
                            // Parse "Name|Direction|Outcome"
                            const parts = changeStr.split('|');

                            let name = changeStr;
                            let direction = 'Changed';
                            let outcome = 'Neutral';

                            if (parts.length === 3) {
                                [name, direction, outcome] = parts;
                            } else {
                                name = changeStr;
                                // Basic inference fallback
                                if (name.toLowerCase().includes('increased')) direction = 'Increased';
                                if (name.toLowerCase().includes('decreased')) direction = 'Decreased';
                            }

                            // 1. Outcome Visuals (Background & Status Icon)
                            let bg = '#f1f5f9';
                            let color = '#475569';
                            let StatusIcon = Minus;

                            const o = outcome.toLowerCase();
                            if (o.includes('improved')) {
                                bg = '#dcfce7'; color = '#166534'; StatusIcon = CheckCircle;
                            } else if (o.includes('worsened')) {
                                bg = '#fee2e2'; color = '#991b1b'; StatusIcon = XCircle;
                            } else if (o.includes('abnormal')) {
                                bg = '#ffedd5'; color = '#9a3412'; StatusIcon = AlertTriangle;
                            }

                            // 2. Direction Visuals (Arrow)
                            const d = direction.toLowerCase();
                            let DirIcon = ArrowRight;
                            if (d.includes('increased')) DirIcon = TrendingUp;
                            if (d.includes('decreased')) DirIcon = TrendingDown;

                            const isOpen = openIndex === idx;

                            return (
                                <div key={idx} style={{ position: 'relative' }}>
                                    <div
                                        onClick={() => setOpenIndex(isOpen ? null : idx)}
                                        style={{
                                            display: 'flex',
                                            alignItems: 'center',
                                            gap: '0.6rem',
                                            padding: '0.5rem 0.8rem',
                                            background: bg,
                                            borderRadius: '8px',
                                            border: `1px solid ${isOpen ? color : bg}`,
                                            fontSize: '0.85rem',
                                            fontWeight: '600',
                                            color: color,
                                            cursor: 'pointer',
                                            transition: 'all 0.2s ease',
                                            userSelect: 'none'
                                        }}
                                    >
                                        {/* Outcome Icon */}
                                        <StatusIcon size={16} strokeWidth={2.5} />

                                        <span>{name}</span>

                                        {/* Chevron Toggle */}
                                        <ChevronDown
                                            size={14}
                                            style={{
                                                marginLeft: '0.4rem',
                                                opacity: 0.7,
                                                transform: isOpen ? 'rotate(180deg)' : 'rotate(0deg)',
                                                transition: 'transform 0.2s'
                                            }}
                                        />
                                    </div>

                                    {/* Expanded Popover */}
                                    {isOpen && (
                                        <div style={{
                                            position: 'absolute',
                                            top: 'calc(100% + 8px)',
                                            left: 0,
                                            zIndex: 20,
                                            background: '#fff',
                                            border: '1px solid var(--border)',
                                            borderRadius: '12px',
                                            boxShadow: '0 4px 20px -5px rgba(0,0,0,0.1)',
                                            padding: '1rem',
                                            minWidth: '220px',
                                            animation: 'fadeIn 0.2s ease'
                                        }}>
                                            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                                                {/* Direction Row */}
                                                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem' }}>
                                                    <div style={{ padding: '4px', background: '#f8fafc', borderRadius: '6px' }}>
                                                        <DirIcon size={14} color="#64748b" />
                                                    </div>
                                                    <div>
                                                        <div style={{ fontSize: '0.7rem', color: '#94a3b8', textTransform: 'uppercase', fontWeight: 700 }}>Trend</div>
                                                        <div style={{ color: 'var(--text-main)', fontWeight: 600 }}>{direction}</div>
                                                    </div>
                                                </div>

                                                <div style={{ height: '1px', background: '#f1f5f9' }}></div>

                                                {/* Outcome Row */}
                                                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem' }}>
                                                    <div style={{ padding: '4px', background: bg, borderRadius: '6px' }}>
                                                        <StatusIcon size={14} color={color} />
                                                    </div>
                                                    <div>
                                                        <div style={{ fontSize: '0.7rem', color: '#94a3b8', textTransform: 'uppercase', fontWeight: 700 }}>Analysis</div>
                                                        <div style={{ color: color, fontWeight: 600 }}>{outcome}</div>
                                                    </div>
                                                </div>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            );
                        })}
                    </div>
                )}
            </div>
        </div>
    );
};

export default Comparison;
