import React, { useState, useEffect } from 'react';
import { ChevronDown, ChevronUp, Info, HelpCircle, AlertTriangle, CheckCircle, ArrowUpCircle, ArrowDownCircle, Minus, Droplet, Activity, Heart, Zap, Clipboard, FileText, User, Utensils, Apple, Moon, Sun, Dumbbell, Footprints, Timer, Brain, Fish, Wheat } from 'lucide-react';
import { Doughnut } from 'react-chartjs-2';
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js';

ChartJS.register(ArcElement, Tooltip, Legend);



// --- Helpers ---

const getStatusColor = (status) => {
    switch (status) {
        case 'High': return '#f87171'; // Light Red (Soft)
        case 'Low': return '#38bdf8';  // Light Blue (Soft)
        case 'Uncertain': return '#9ca3af'; // Gray (Neutral)
        case 'Detected': return '#64748b'; // Slate
        case 'Normal':
        default: return '#4ade80'; // Light Green (Soft)
    }
};

const getStatusIcon = (status, size = 18) => {
    const color = getStatusColor(status);
    const bg = `${color}20`; // 20% opacity for background

    const iconStyle = { fill: `${color}20` }; // optional fill effect if needed, but we use Lucide outline icons mostly

    switch (status) {
        case 'High': return <ArrowUpCircle size={size} color={color} fill={bg} />;
        case 'Low': return <ArrowDownCircle size={size} color={color} fill={bg} />;
        case 'Uncertain': return <HelpCircle size={size} color={color} fill={bg} />;
        case 'Detected': return <Minus size={size} color={color} />;
        case 'Normal':
        default: return <CheckCircle size={size} color={color} fill={bg} />;
    }
};

const getPanelIcon = (title, size = 20) => {
    const t = title.toLowerCase();
    if (t.includes('cbc') || t.includes('blood') || t.includes('hemogram')) return <Droplet size={size} color="#ef4444" fill="#fee2e2" />;
    if (t.includes('lipid') || t.includes('cholesterol') || t.includes('cardio')) return <Heart size={size} color="#ec4899" fill="#fce7f3" />;
    if (t.includes('metabolic') || t.includes('kidney') || t.includes('liver') || t.includes('glucose')) return <Activity size={size} color="#8b5cf6" fill="#ede9fe" />;
    if (t.includes('thyroid') || t.includes('tsh')) return <Zap size={size} color="#f59e0b" fill="#fef3c7" />;
    return <Clipboard size={size} color="#64748b" fill="#f1f5f9" />;
};



const BiomarkerExplanationFormatter = ({ text }) => {
    if (!text) return null;
    const parts = { intro: [] };
    let currentKey = 'intro';

    text.split('\n').forEach(line => {
        const t = line.trim();
        if (!t) return;
        if (t.includes('**WHAT THIS MEANS**')) { currentKey = 'mean'; parts[currentKey] = []; return; }
        if (t.includes('**COMMON REASONS**')) { currentKey = 'reasons'; parts[currentKey] = []; return; }
        if (t.includes('**WHO TO CONSULT**')) { currentKey = 'consult'; parts[currentKey] = []; return; }

        if (!parts[currentKey]) parts[currentKey] = [];
        parts[currentKey].push(t.replace(/^-/, '').replace(/^\*/, '').trim());
    });

    // If only intro (Normal/Detected items effectively)
    if (!parts.mean && !parts.reasons && parts.intro.length > 0) {
        return <div style={{ lineHeight: '1.6', color: 'var(--text-muted)' }}>{text}</div>;
    }

    return (
        <div style={{ fontSize: '0.95rem', color: 'var(--text-main)', lineHeight: '1.6' }}>
            {/* What This Means */}
            {(parts.mean || (parts.intro.length > 0)) && (
                <div style={{ marginBottom: '1.5rem' }}>
                    <h4 style={{ fontSize: '0.85rem', color: '#64748b', fontWeight: '700', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '0.8rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <FileText size={16} /> What This Means
                    </h4>
                    <ul style={{ paddingLeft: '0', listStyle: 'none' }}>
                        {(parts.mean || parts.intro).map((l, i) => (
                            <li key={i} style={{ marginBottom: '0.5rem', paddingLeft: '1.2rem', position: 'relative' }}>
                                <span style={{ position: 'absolute', left: 0, color: '#94a3b8' }}>•</span>
                                {l}
                            </li>
                        ))}
                    </ul>
                </div>
            )}

            {/* Common Reasons */}
            {parts.reasons && (
                <div style={{ marginBottom: '1.5rem' }}>
                    <h4 style={{ fontSize: '0.85rem', color: '#64748b', fontWeight: '700', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '0.8rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <Activity size={16} /> Common Reasons
                    </h4>
                    <ul style={{ paddingLeft: '0', listStyle: 'none' }}>
                        {parts.reasons.map((l, i) => (
                            <li key={i} style={{ marginBottom: '0.5rem', paddingLeft: '1.2rem', position: 'relative' }}>
                                <span style={{ position: 'absolute', left: 0, color: '#94a3b8' }}>•</span>
                                {l}
                            </li>
                        ))}
                    </ul>
                </div>
            )}

            {/* Who To Consult */}
            {parts.consult && (
                <div style={{ marginTop: '1.5rem', padding: '1rem', background: '#f0f9ff', borderRadius: '12px', border: '1px solid #bae6fd', display: 'flex', gap: '1rem', alignItems: 'center' }}>
                    <div style={{ background: '#fff', padding: '0.5rem', borderRadius: '50%', boxShadow: '0 2px 4px rgba(0,0,0,0.05)' }}>
                        <User size={18} color="#0284c7" />
                    </div>
                    <div>
                        <span style={{ fontWeight: '700', color: '#0369a1', display: 'block', fontSize: '0.9rem', marginBottom: '0.2rem' }}>Who to Consult</span>
                        <div style={{ fontSize: '0.9rem', color: '#0c4a6e' }}>
                            {parts.consult.map((l, i) => <div key={i}>{l.replace(/^Recommendation:/, '')}</div>)}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

const CompactBiomarkerRow = ({ item }) => (
    <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        padding: '0.8rem 1rem',
        borderBottom: '1px solid var(--border)',
        background: '#fff'
    }} className="row-hover">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
            {getStatusIcon(item.status, 16)}
            <span style={{ fontWeight: '500', color: 'var(--text-main)' }}>{item.name}</span>
        </div>
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'baseline' }}>
            <span style={{ fontWeight: 'bold', fontSize: '1rem' }}>{item.value}</span>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{item.unit}</span>
        </div>
    </div>
);

// --- New Components ---

const PatientDetailsCard = ({ patientName = "Guest User", reportDate, fileName, age, gender }) => (
    <div className="card" style={{
        marginBottom: '2rem',
        padding: '1.5rem 2rem',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        background: '#fff',
        borderLeft: '5px solid var(--primary)'
    }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div style={{ padding: '0.8rem', background: '#f0f9ff', borderRadius: '50%' }}>
                <User size={24} color="var(--primary)" />
            </div>
            <div>
                <h2 style={{ fontSize: '1.2rem', fontWeight: '800', color: 'var(--text-main)', margin: 0 }}>{patientName}</h2>
                <div style={{ fontSize: '0.9rem', color: 'var(--text-muted)', marginTop: '0.2rem', display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                    <span>Report Analysis</span>
                    {(age || gender) && (
                        <>
                            <span style={{ width: '4px', height: '4px', background: '#cbd5e1', borderRadius: '50%' }}></span>
                            <span>{age ? `${age}` : ''} {gender ? `(${gender})` : ''}</span>
                        </>
                    )}
                </div>
            </div>
        </div>
        <div style={{ textAlign: 'right', fontSize: '0.9rem', color: 'var(--text-muted)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', justifyContent: 'flex-end', marginBottom: '0.3rem' }}>
                <FileText size={16} /> {fileName || "Uploaded Report"}
            </div>
            {reportDate && (
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', justifyContent: 'flex-end' }}>
                    <Clipboard size={16} /> {reportDate}
                </div>
            )}
        </div>
    </div>
);

const StatusCard = ({ icon: Icon, label, count, color, bgColor }) => (
    <div style={{
        background: bgColor,
        borderRadius: '12px',
        padding: '1rem',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '0.5rem',
        border: `1px solid ${color}30`,
        height: '100%',
        boxSizing: 'border-box'
    }}>
        <Icon size={20} color={color} />
        <div style={{ fontSize: '1.4rem', fontWeight: '800', color: 'var(--text-main)', lineHeight: 1 }}>{count}</div>
        <div style={{ fontSize: '0.75rem', fontWeight: '700', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{label}</div>
    </div>
);

const CategoryCard = ({ title, icon, items, onClick }) => {
    const critical = items.filter(i => i.status === 'High' || i.status === 'Low').length;
    const attention = items.filter(i => i.status === 'Uncertain').length;
    const normal = items.filter(i => i.status === 'Normal' || i.status === 'Detected').length;

    // Distinct Square Card Design
    return (
        <div
            onClick={onClick}
            className="card hover-lift category-card"
            style={{ cursor: 'pointer' }}
        >
            <div className="category-icon">
                {React.cloneElement(icon, { size: 20 })}
            </div>
            <div>
                <h4 className="category-title">{title}</h4>
                <div className="category-subtext">
                    {items.length} Biomarkers
                </div>
                {/* Status Pills */}
                <div className="category-status">
                    {critical > 0 && <span style={{ width: '8px', height: '8px', background: '#ef4444', borderRadius: '50%' }} title="Critical Issues"></span>}
                    {attention > 0 && <span style={{ width: '8px', height: '8px', background: '#f59e0b', borderRadius: '50%' }} title="Attention Needed"></span>}
                    {normal > 0 && <span style={{ width: '8px', height: '8px', background: '#22c55e', borderRadius: '50%' }} title="Normal"></span>}
                </div>
            </div>
        </div>
    );
};

// --- New Recommendation Section UI ---
const RECOMMENDATION_RULES = [
    {
        biomarker: 'Platelets',
        status: ['High'],
        recommendations: {
            diet: [
                { icon: 'Fish', name: 'Omega-3 Rich', benefit: 'Fatty Fish / Flax' },
                { icon: 'Utensils', name: 'Turmeric', benefit: 'Anti-inflammatory' },
                { icon: 'Droplet', name: 'Hydration', benefit: 'Supports circulation' }
            ],
            lifestyle: [
                { icon: 'Activity', name: 'Avoid Injury', benefit: 'Minimize bleeding risk' },
                { icon: 'Brain', name: 'Stress Mfg', benefit: 'Cortisol management' },
                { icon: 'Droplet', name: 'Water Intake', benefit: 'Maintains viscosity' }
            ]
        }
    },
    {
        biomarker: 'Platelets',
        status: ['Low'],
        recommendations: {
            diet: [
                { icon: 'Apple', name: 'Papaya Leaf', benefit: 'Platelet booster' },
                { icon: 'Apple', name: 'Folate Rich', benefit: 'Green Veggies' },
                { icon: 'Utensils', name: 'Vitamin C', benefit: 'Better absorption' }
            ],
            lifestyle: [
                { icon: 'Activity', name: 'Rest', benefit: 'Avoid exertion' },
                { icon: 'Brain', name: 'Safety', benefit: 'Prevent bruising' },
                { icon: 'Moon', name: 'Sleep', benefit: 'Recovery' }
            ]
        }
    },
    {
        biomarker: 'Glucose',
        status: ['High'],
        recommendations: {
            diet: [
                { icon: 'Apple', name: 'Low-GI Fruits', benefit: 'Berries / Apples' },
                { icon: 'Wheat', name: 'Fiber (Oats)', benefit: 'Slows sugar spike' },
                { icon: 'Utensils', name: 'Cinnamon', benefit: 'Metabolic support' }
            ],
            lifestyle: [
                { icon: 'Footprints', name: 'Post-meal Walk', benefit: 'Uses extra glucose' },
                { icon: 'Dumbbell', name: 'Resistance', benefit: 'Insulin sensitivity' },
                { icon: 'Brain', name: 'Stress Less', benefit: 'Lowers cortisol' }
            ]
        }
    },
    {
        biomarker: 'HDL',
        status: ['Low'],
        recommendations: {
            diet: [
                { icon: 'Utensils', name: 'Healthy Fats', benefit: 'Avocado / Olive Oil' },
                { icon: 'Fish', name: 'Fatty Fish', benefit: 'Boosts HDL' },
                { icon: 'Utensils', name: 'Nuts (Walnuts)', benefit: 'Heart health' }
            ],
            lifestyle: [
                { icon: 'Activity', name: 'Cardio', benefit: 'Raises HDL' },
                { icon: 'Dumbbell', name: 'Weight Training', benefit: 'Metabolic boost' },
                { icon: 'Moon', name: 'No Smoking', benefit: 'Vascular health' }
            ]
        }
    }
];

const GENERAL_WELLNESS_DIET = [
    { icon: 'Apple', name: 'Berries', benefit: 'Antioxidants' },
    { icon: 'Wheat', name: 'Whole Grains', benefit: 'Fiber source' },
    { icon: 'Utensils', name: 'Lean Protein', benefit: 'Muscle maintenance' },
    { icon: 'Droplet', name: 'Water', benefit: 'Hydration' },
    { icon: 'Utensils', name: 'Leafy Greens', benefit: 'Micronutrients' }
];

const GENERAL_WELLNESS_LIFESTYLE = [
    { icon: 'Footprints', name: 'Daily Walk', benefit: 'Circulation' },
    { icon: 'Moon', name: '8h Sleep', benefit: 'Recovery' },
    { icon: 'Brain', name: 'Meditation', benefit: 'Stress relief' },
    { icon: 'Sun', name: 'Sunlight', benefit: 'Vitamin D' },
    { icon: 'Activity', name: 'Stretching', benefit: 'Flexibility' }
];

const getRecommendations = (biomarkers) => {
    const dietRecs = new Map();
    const lifestyleRecs = new Map();

    // 1. Specific Rules
    biomarkers.forEach(bm => {
        if (bm.status !== 'Normal' && bm.status !== 'Detected') {
            RECOMMENDATION_RULES.forEach(rule => {
                // Heuristic matching
                const ruleMatch = bm.name.includes(rule.biomarker) || (rule.biomarker === 'HDL' && bm.name.includes('HDL')) || (rule.biomarker === 'Platelets' && bm.name.includes('Platelet'));

                if (ruleMatch && rule.status.includes(bm.status)) {
                    rule.recommendations.diet.forEach(rec => dietRecs.set(rec.name, rec));
                    rule.recommendations.lifestyle.forEach(rec => lifestyleRecs.set(rec.name, rec));
                }
            });
        }
    });

    // 2. Fallbacks to ensure Min 3
    let finalDiet = Array.from(dietRecs.values());
    let finalLifestyle = Array.from(lifestyleRecs.values());

    let idx = 0;
    while (finalDiet.length < 4 && idx < GENERAL_WELLNESS_DIET.length) {
        const item = GENERAL_WELLNESS_DIET[idx++];
        if (!dietRecs.has(item.name)) finalDiet.push(item);
    }

    idx = 0;
    while (finalLifestyle.length < 4 && idx < GENERAL_WELLNESS_LIFESTYLE.length) {
        const item = GENERAL_WELLNESS_LIFESTYLE[idx++];
        if (!lifestyleRecs.has(item.name)) finalLifestyle.push(item);
    }

    return {
        diet: finalDiet.slice(0, 4), // Strictly Cap at 5
        lifestyle: finalLifestyle.slice(0, 4) // Strictly Cap at 5
    };
};

const IconMap = { Apple, Utensils, Moon, Activity, Footprints, Dumbbell, Brain, Droplet, Fish, Wheat, Sun };

const RecommendedChangesSection = ({ biomarkers }) => {
    const { diet, lifestyle } = getRecommendations(biomarkers);

    // Ensure exactly 4 items for perfect symmetry (filling from defaults if needed was handled in getRecommendations)
    const diet4 = diet.slice(0, 4);
    const lifestyle4 = lifestyle.slice(0, 4);

    return (
        <div style={{ marginBottom: '3rem', padding: '2rem', background: '#fff', borderRadius: '24px', border: '1px solid #f1f5f9', boxShadow: '0 4px 20px -5px rgba(0,0,0,0.03)' }}>
            <h2 style={{ fontSize: '1.25rem', fontWeight: '700', marginBottom: '2rem', color: '#1e293b', display: 'flex', alignItems: 'center', gap: '0.6rem', justifyContent: 'center', letterSpacing: '-0.02em' }}>
                <Zap size={20} color="#d97706" fill="#fef3c7" /> Recommended Changes
            </h2>

            {/* Diet Section - 4 ITEMS ROW */}
            <div style={{ marginBottom: '2.5rem' }}>
                <h3 style={{ fontSize: '0.85rem', fontWeight: '700', marginBottom: '1.2rem', color: '#b45309', textTransform: 'uppercase', letterSpacing: '0.05em', textAlign: 'center', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}>
                    <div style={{ width: 5, height: 5, background: '#d97706', borderRadius: '50%' }}></div> Dietary Additions
                </h3>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1.5rem', justifyContent: 'center' }}>
                    {diet4.map((item, i) => {
                        const I = IconMap[item.icon] || Apple;
                        return (
                            <div key={i} style={{
                                width: '90px',
                                height: '90px',
                                borderRadius: '50%',
                                background: '#fefce8',
                                border: '1px solid #fde047',
                                display: 'flex',
                                flexDirection: 'column',
                                alignItems: 'center',
                                justifyContent: 'center',
                                textAlign: 'center',
                                padding: '0.5rem',
                                boxShadow: '0 2px 4px rgba(0,0,0,0.02)',
                                transition: 'all 0.2s ease',
                                cursor: 'default'
                            }}
                                onMouseEnter={(e) => { e.currentTarget.style.transform = 'translateY(-2px)'; e.currentTarget.style.boxShadow = '0 8px 12px -2px rgba(0,0,0,0.05)'; }}
                                onMouseLeave={(e) => { e.currentTarget.style.transform = 'translateY(0)'; e.currentTarget.style.boxShadow = '0 2px 4px rgba(0,0,0,0.02)'; }}
                            >
                                <div style={{ marginBottom: '0.2rem' }}><I size={16} color="#b45309" strokeWidth={2} /></div>
                                <div style={{ fontWeight: 700, color: '#451a03', fontSize: '0.65rem', lineHeight: '1.1', marginBottom: '0.1rem' }}>{item.name}</div>
                                <div style={{ fontSize: '0.55rem', color: '#92400e', lineHeight: '1.1', maxWidth: '90%' }}>{item.benefit}</div>
                            </div>
                        )
                    })}
                </div>
            </div>

            {/* Lifestyle Section - 4 ITEMS ROW */}
            <div>
                <h3 style={{ fontSize: '0.85rem', fontWeight: '700', marginBottom: '1.2rem', color: '#0f766e', textTransform: 'uppercase', letterSpacing: '0.05em', textAlign: 'center', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}>
                    <div style={{ width: 5, height: 5, background: '#0d9488', transform: 'rotate(45deg)' }}></div> Lifestyle Changes
                </h3>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1.2rem', justifyContent: 'center' }}>
                    {lifestyle4.map((item, i) => {
                        const I = IconMap[item.icon] || Activity;
                        return (
                            <div key={i} style={{
                                width: '100px',
                                height: '86px',
                                position: 'relative',
                                transition: 'transform 0.2s ease',
                                filter: 'drop-shadow(0px 2px 3px rgba(0,0,0,0.04))',
                                cursor: 'default'
                            }}
                                onMouseEnter={(e) => e.currentTarget.style.transform = 'scale(1.05)'}
                                onMouseLeave={(e) => e.currentTarget.style.transform = 'scale(1)'}
                            >
                                {/* Border Background */}
                                <div style={{
                                    position: 'absolute', inset: 0,
                                    background: '#0f766e',
                                    clipPath: 'polygon(25% 0%, 75% 0%, 100% 50%, 75% 100%, 25% 100%, 0% 50%)',
                                }}></div>

                                {/* Content Foreground */}
                                <div style={{
                                    position: 'absolute',
                                    top: 1, left: 1, right: 1, bottom: 1,
                                    background: '#f0fdfa',
                                    clipPath: 'polygon(25% 0%, 75% 0%, 100% 50%, 75% 100%, 25% 100%, 0% 50%)',
                                    display: 'flex',
                                    flexDirection: 'column',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    textAlign: 'center',
                                    padding: '0 0.8rem'
                                }}>
                                    <I size={16} color="#0f766e" strokeWidth={2} style={{ marginBottom: '0.2rem' }} />
                                    <div style={{ fontWeight: 700, fontSize: '0.65rem', color: '#134e4a', marginBottom: '0.1rem', lineHeight: '1.1' }}>{item.name}</div>
                                    <div style={{ fontSize: '0.55rem', color: '#115e59', lineHeight: '1.1' }}>{item.benefit}</div>
                                </div>
                            </div>
                        )
                    })}
                </div>
            </div>

            <div style={{ marginTop: '2.5rem', textAlign: 'center', fontSize: '0.7rem', color: '#94a3b8', fontStyle: 'italic', borderTop: '1px solid #f1f5f9', paddingTop: '1rem', maxWidth: '300px', margin: '2.5rem auto 0 auto' }}>
                General wellness guidance, not medical advice.
            </div>
        </div>
    );
};

// --- Refactored Sections ---

const Overview = ({ healthScore, biomarkers, onNavigate }) => {
    // Filter out 'Not Assessed' from Attention List (Dashboard)
    const attentionList = biomarkers.filter(b => b.status !== 'Normal' && b.status !== 'Detected' && b.status !== 'Not Assessed');

    // Counts for Status Breakdown
    const optimalCount = biomarkers.filter(b => b.status === 'Normal').length;
    const normalCount = biomarkers.filter(b => b.status === 'Detected').length; // Mapping 'Detected' to 'Normal' bucket
    // "The biomarker does not affect health score calculations or critical/attention counts."
    // So Uncertain items are excluded from 'attentionCount'.
    const attentionCount = biomarkers.filter(b => b.status !== 'Normal' && b.status !== 'Detected' && b.status !== 'Not Assessed' && b.status !== 'High' && b.status !== 'Low').length;
    // (Likely 0 unless new statuses vary)

    const criticalCount = biomarkers.filter(b => b.status === 'High' || b.status === 'Low').length;

    return (
        <div style={{ marginBottom: '3rem' }}>
            <h1 style={{ fontSize: '1.8rem', fontWeight: '800', marginBottom: '1.5rem', color: 'var(--text-main)', letterSpacing: '-0.02em' }}>Report Review</h1>

            <section className="report-overview">
                {/* Row 1: Health Score & Status Grid - STRICT 50/50 Grid enforced by CSS index.css .overview-row */}
                <div className="overview-row" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
                    {/* Left: Health Score */}
                    <div className="card" style={{ padding: '2rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100%' }}>
                        <div style={{ width: '160px', height: '160px', position: 'relative' }}>
                            <Doughnut
                                data={{
                                    labels: ['Score', ''],
                                    datasets: [{
                                        data: [healthScore, 100 - healthScore],
                                        backgroundColor: [healthScore > 70 ? '#22c55e' : (healthScore > 40 ? '#f59e0b' : '#ef4444'), 'rgba(0,0,0,0.05)'],
                                        borderWidth: 0,
                                        circumference: 360,
                                        cutout: '85%'
                                    }]
                                }}
                                options={{ plugins: { legend: false, tooltip: false }, maintainAspectRatio: false }}
                            />
                            <div style={{ position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%, -50%)', textAlign: 'center' }}>
                                <div style={{ fontSize: '3rem', fontWeight: '800', lineHeight: 1, color: 'var(--text-main)' }}>{healthScore}</div>
                            </div>
                        </div>
                        <div style={{ marginTop: '1.2rem', textAlign: 'center' }}>
                            <div style={{ fontWeight: '700', fontSize: '1.1rem', color: 'var(--text-main)' }}>Health Score</div>
                        </div>
                    </div>

                    {/* Right: Status Breakdown Grid */}
                    <div className="card" style={{ padding: '2rem', display: 'flex', flexDirection: 'column', height: '100%', justifyContent: 'center' }}>
                        <h3 style={{ fontSize: '1rem', fontWeight: '700', marginBottom: '1.5rem', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <Activity size={18} /> Status Breakdown
                        </h3>
                        {/* 2x2 Grid for status cards */}
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gridTemplateRows: '1fr 1fr', gap: '1rem', flex: 1 }}>
                            <StatusCard icon={CheckCircle} label="Optimal" count={optimalCount} color="#22c55e" bgColor="#f0fdf4" />
                            <StatusCard icon={Minus} label="Normal" count={normalCount} color="#64748b" bgColor="#f8fafc" />
                            <StatusCard icon={HelpCircle} label="Attention" count={attentionCount} color="#f59e0b" bgColor="#fffbeb" />
                            <StatusCard icon={AlertTriangle} label="Critical" count={criticalCount} color="#ef4444" bgColor="#fef2f2" />
                        </div>
                    </div>
                </div>

                {/* Row 2: Attention Required */}
                <div className="attention-row">
                    {attentionList.length > 0 && (
                        <div style={{ padding: '2rem', borderRadius: '12px', border: '1px solid var(--border)' }}>
                            <h3 style={{ fontSize: '1rem', fontWeight: '800', marginBottom: '1.5rem', color: '#92400E' }}>
                                <AlertTriangle size={20} /> Attention Required
                            </h3>
                            <div className="attention-grid">
                                {attentionList.map((item, idx) => (
                                    <div
                                        key={idx}
                                        className="card hover-lift"
                                        onClick={() => onNavigate(item.category)}
                                        style={{ padding: '1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', cursor: 'pointer' }}
                                    >
                                        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                                            {getStatusIcon(item.status, 24)}
                                            <div>
                                                <div style={{ fontWeight: '700' }}>{item.name}</div>
                                                <div style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>
                                                    {item.value} {item.unit}
                                                </div>
                                            </div>
                                        </div>
                                        <div style={{ fontWeight: '700', fontSize: '0.8rem', color: getStatusColor(item.status) }}>
                                            {item.status}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            </section>
        </div>
    );
};

const GroupSection = ({ id, title, items, forceOpen = false }) => {
    if (!items || items.length === 0) return null;

    // Split into Normal and Attention needed
    // 'Uncertain' items are still visually separate from 'Normal', so we keep them in the expanded list.
    // However, they are "Not Assessed", effectively neutral.
    const attentionItems = items.filter(i => i.status !== 'Normal');
    const normalItems = items.filter(i => i.status === 'Normal');

    // Count ONLY critical/warn for the "Needs Attention" badge in header to match dashboard logic? 
    // Or keep simple? "Needs Attention" implies "Review this". "Uncertain" should be reviewed.
    // Dashboard says "does not affect critical/attention counts".
    // I will adjust the Header badge count to exclude Uncertain.
    const realAttentionCount = attentionItems.filter(i => i.status !== 'Not Assessed').length;
    const notAssessedCount = attentionItems.filter(i => i.status === 'Not Assessed').length;

    const [isOpen, setIsOpen] = useState(forceOpen);

    // Auto-expand if forceOpen changes to true
    useEffect(() => {
        if (forceOpen) setIsOpen(true);
    }, [forceOpen]);

    return (
        <div id={id} style={{ marginBottom: '1.5rem', border: '1px solid var(--border)', borderRadius: '16px', overflow: 'hidden', background: '#fff', boxShadow: '0 2px 4px rgba(0,0,0,0.02)' }}>
            <div
                onClick={() => setIsOpen(!isOpen)}
                style={{
                    padding: '1.2rem 1.5rem',
                    background: isOpen ? '#f8fafc' : '#fff',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    cursor: 'pointer',
                    userSelect: 'none',
                    transition: 'background 0.2s'
                }}
            >
                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    <div style={{ padding: '0.6rem', background: '#f1f5f9', borderRadius: '12px' }}>
                        {getPanelIcon(title, 24)}
                    </div>
                    <div>
                        <h3 style={{ fontSize: '1.1rem', fontWeight: '800', color: 'var(--text-main)', margin: 0, letterSpacing: '-0.01em' }}>{title}</h3>
                        <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '0.3rem', fontWeight: '500' }}>
                            <span style={{ color: '#22c55e', display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}><CheckCircle size={12} /> {normalItems.length} Normal</span>
                            {realAttentionCount > 0 && (
                                <>
                                    <span style={{ margin: '0 0.6rem', color: '#cbd5e1' }}>|</span>
                                    <span style={{ color: '#f59e0b', display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}><AlertTriangle size={12} /> {realAttentionCount} Needs Attention</span>
                                </>
                            )}
                            {/* Optional: Show Not Assessed count? User didn't ask, but it's good UX. */}
                            {notAssessedCount > 0 && (
                                <>
                                    <span style={{ margin: '0 0.6rem', color: '#cbd5e1' }}>|</span>
                                    <span style={{ color: '#94a3b8', display: 'inline-flex', alignItems: 'center', gap: '0.3rem' }}><HelpCircle size={12} /> {notAssessedCount} Not Assessed</span>
                                </>
                            )}
                        </div>
                    </div>
                </div>
                <div style={{ color: '#94a3b8' }}>
                    <ChevronDown size={22} className={`rotate-icon ${isOpen ? 'rotate-180' : ''}`} />
                </div>
            </div>

            {isOpen && (
                <div style={{ borderTop: '1px solid var(--border)' }}>
                    {/* Attention / Not Assessed Items First - Always Expanded Cards */}
                    {attentionItems.map((item, idx) => (
                        <div key={idx} style={{ padding: '0 1.5rem 1.5rem 1.5rem', marginTop: idx === 0 ? '1.5rem' : 0 }}>
                            <BiomarkerCard item={item} defaultExpanded={true} />
                        </div>
                    ))}

                    {/* Normal Items - Compact List */}
                    {normalItems.length > 0 && (
                        <div style={{ borderTop: attentionItems.length > 0 ? '1px solid var(--border)' : 'none' }}>
                            {normalItems.map((item, idx) => (
                                <CompactBiomarkerRow key={idx} item={item} />
                            ))}
                        </div>
                    )}
                </div>
            )}
        </div>
    );
};

const BiomarkerCard = ({ item, defaultExpanded = false }) => {
    const [expanded, setExpanded] = useState(defaultExpanded);
    const isNotAssessed = item.status === 'Not Assessed';

    // Override color and label for Not Assessed
    const color = isNotAssessed ? '#94a3b8' : getStatusColor(item.status);
    const statusLabel = item.status; // already "Not Assessed"

    const icon = getStatusIcon(item.status, 20);

    const displayValue = (isNotAssessed && (item.value === 0.0 || item.value === null)) ? "?" : item.value;

    return (
        <div
            className="card"
            style={{
                padding: '1.2rem',
                borderLeft: `5px solid ${color}`,
                borderRadius: '12px',
                background: '#fff',
                marginBottom: '0',
                position: 'relative',
                boxShadow: expanded ? '0 4px 12px rgba(0,0,0,0.05)' : '0 1px 3px rgba(0,0,0,0.02)',
                transition: 'all 0.2s ease'
            }}
        >
            <div
                style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', cursor: 'pointer' }}
                onClick={() => setExpanded(!expanded)}
            >
                <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                    {/* Status Icon on Left for clear scanning */}
                    <div style={{ padding: '0.5rem', background: `${color}15`, borderRadius: '50%' }}>
                        {icon}
                    </div>
                    <div>
                        <h3 style={{ fontSize: '1.05rem', fontWeight: '700', color: 'var(--text-main)', margin: 0 }}>{item.name}</h3>
                        <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.4rem', marginTop: '0.2rem' }}>
                            <span style={{ fontSize: '1.4rem', fontWeight: '800', color: 'var(--text-main)' }}>{displayValue}</span>
                            <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>{item.unit}</span>
                        </div>
                        {/* HELPER TEXT FOR NOT ASSESSED */}
                        {isNotAssessed && (
                            <div style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: '0.3rem', fontStyle: 'italic', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                                <HelpCircle size={10} /> Reported in a non-standard unit format; automatic evaluation not applied.
                            </div>
                        )}
                    </div>
                </div>

                <div style={{ textAlign: 'right', display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '0.4rem' }}>
                    <div style={{
                        fontSize: '0.75rem',
                        padding: '0.2rem 0.8rem',
                        borderRadius: '99px',
                        background: `${color}20`, // low opacity background 
                        color: color,
                        fontWeight: '700',
                        textTransform: 'uppercase',
                        letterSpacing: '0.05em'
                    }}>
                        {statusLabel}
                    </div>
                    {/* Toggle Icon */}
                    <ChevronDown size={16} color="var(--text-muted)" className={`rotate-icon ${expanded ? 'rotate-180' : ''}`} />
                </div>
            </div>

            {expanded && (
                <div style={{
                    marginTop: '1.2rem',
                    paddingTop: '1.2rem',
                    borderTop: '1px solid var(--border)',
                    animation: 'fadeIn 0.3s ease'
                }}>
                    <BiomarkerExplanationFormatter text={item.explanation} />
                </div>
            )}
        </div>
    );
};

const Results = ({ analysis, filename }) => {
    const { biomarkers, health_score, summary, patient_details } = analysis;
    console.log("Analyzed Patient Details:", patient_details);
    const [expandedCategory, setExpandedCategory] = useState(null);

    // --- Data Preparation ---
    const groups = [
        {
            id: 'cbc',
            title: 'CBC (Complete Blood Count)',
            items: biomarkers.filter(b => b.category === 'CBC')
        },
        {
            id: 'diff',
            title: 'WBC Differential',
            items: biomarkers.filter(b => b.category === 'WBC Differential')
        },
        {
            id: 'metabolic',
            title: 'Metabolic Panel',
            items: biomarkers.filter(b => b.category === 'Metabolic')
        },
        {
            id: 'renal',
            title: 'Renal Function (KFT)',
            items: biomarkers.filter(b => b.category === 'Renal Profile')
        },
        {
            id: 'liver',
            title: 'Liver Function (LFT)',
            items: biomarkers.filter(b => b.category === 'Liver Profile')
        },
        {
            id: 'lipid',
            title: 'Lipid Profile',
            items: biomarkers.filter(b => b.category === 'Lipid')
        },
        {
            id: 'thyroid',
            title: 'Thyroid Profile',
            items: biomarkers.filter(b => b.category === 'Thyroid')
        },
        {
            id: 'inflammation',
            title: 'Inflammation Markers',
            items: biomarkers.filter(b => b.category === 'Inflammation')
        }
    ];

    // collect others
    const shownIds = new Set(groups.flatMap(g => g.items.map(b => b.name)));
    const otherItems = biomarkers.filter(b => !shownIds.has(b.name));
    if (otherItems.length > 0) {
        groups.push({ id: 'others', title: 'Other Findings', items: otherItems });
    }

    // --- Navigation Logic ---
    const handleNavigation = (identifier) => {
        // 1. Resolve Target ID
        let targetId = 'others';
        const raw = (identifier || '').toString().toLowerCase();

        // Check against stable IDs first
        const knownIds = groups.map(g => g.id);
        if (knownIds.includes(raw)) {
            targetId = raw;
        } else {
            // Text-based fallback mapping
            if (raw.includes('cbc') || raw.includes('blood')) targetId = 'cbc';
            else if (raw.includes('differential') || raw.includes('wbc')) targetId = 'diff';
            else if (raw.includes('metabolic') || raw.includes('glucose')) targetId = 'metabolic';
            else if (raw.includes('renal') || raw.includes('kidney') || raw.includes('urea') || raw.includes('creatinine')) targetId = 'renal';
            else if (raw.includes('liver') || raw.includes('hepatic') || raw.includes('sgot') || raw.includes('bilirubin')) targetId = 'liver';
            else if (raw.includes('lipid') || raw.includes('cholesterol')) targetId = 'lipid';
            else if (raw.includes('thyroid') || raw.includes('tsh')) targetId = 'thyroid';
            else if (raw.includes('inflammation') || raw.includes('esr')) targetId = 'inflammation';
        }

        // 2. Expand & Scroll
        setExpandedCategory(targetId);

        // Small delay to allow state update/rendering
        setTimeout(() => {
            const sectionEl = document.getElementById(`category-${targetId}`);
            if (sectionEl) {
                // Scroll to the category header container
                const yOffset = -20; // Slight offset for breathing room
                const y = sectionEl.getBoundingClientRect().top + window.pageYOffset + yOffset;
                window.scrollTo({ top: y, behavior: 'smooth' });
            }
        }, 50);
    };

    return (
        <div style={{ marginTop: '2rem', maxWidth: '1000px', margin: '2rem auto' }}>

            {/* 1. Patient Details Card */}
            <PatientDetailsCard
                patientName={patient_details?.name || "Guest Patient"}
                fileName={filename || "Uploaded Report"}
                reportDate={patient_details?.report_date || new Date().toLocaleDateString()}
                age={patient_details?.age}
                gender={patient_details?.gender}
            />

            {/* 2. Report Review (Overview) */}
            <Overview healthScore={health_score} biomarkers={biomarkers} onNavigate={handleNavigation} />

            {/* 3. Category Assessment (Navigation Only) */}
            <div style={{ marginBottom: '4rem' }}>
                <h2 style={{ fontSize: '1.4rem', fontWeight: '800', marginBottom: '1.5rem', color: 'var(--text-main)' }}>Category Assessment</h2>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '2rem' }}>
                    {groups.map(g => (
                        g.items.length > 0 && (
                            <CategoryCard
                                key={g.id}
                                title={g.title}
                                icon={getPanelIcon(g.title)}
                                items={g.items}
                                onClick={() => handleNavigation(g.id)}
                            />
                        )
                    ))}
                </div>
            </div>

            {/* 4. Detailed Analysis (Accordions) */}
            <div style={{ marginBottom: '4rem' }}>
                <h2 style={{ fontSize: '1.4rem', fontWeight: '800', marginBottom: '1.5rem', color: 'var(--text-main)' }}>Detailed Analysis</h2>
                {groups.map(g => (
                    <GroupSection
                        key={g.id}
                        id={`category-${g.id}`}
                        title={g.title}
                        items={g.items}
                        forceOpen={expandedCategory === g.id}
                    />
                ))}
            </div>

            {/* 5. Overall Health Assessment */}
            <div style={{ marginBottom: '4rem', padding: '2rem', background: '#faf5ff', borderRadius: '20px', border: '1px solid #e9d5ff' }}>
                <h2 style={{ fontSize: '1.2rem', fontWeight: '800', marginBottom: '1rem', color: '#7e22ce', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <Activity size={24} /> Overall Health Assessment
                </h2>
                <ul style={{ paddingLeft: '1.5rem', margin: 0, color: '#6b21a8' }}>
                    {summary ? summary.split('. ').filter(s => s.trim().length > 0).map((sentence, idx) => (
                        <li key={idx} style={{ marginBottom: '0.5rem', lineHeight: '1.6', fontSize: '1.05rem' }}>
                            {sentence.trim()}{!sentence.trim().endsWith('.') ? '.' : ''}
                        </li>
                    )) : <li>No summary available.</li>}
                </ul>
            </div>

            {/* 6. Recommended Changes */}
            <RecommendedChangesSection biomarkers={biomarkers} />

            {/* 7. Follow-up Recommendations */}
            <div style={{ marginBottom: '2rem', padding: '2rem', background: '#ecfdf5', borderRadius: '20px', border: '1px solid #d1fae5' }}>
                <h2 style={{ fontSize: '1.2rem', fontWeight: '800', marginBottom: '1rem', color: '#065f46', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <CheckCircle size={24} /> Recommended Follow-up
                </h2>
                <ul style={{ paddingLeft: '1.5rem', margin: 0, color: '#064e3b' }}>
                    <li style={{ marginBottom: '0.5rem', lineHeight: '1.6' }}>
                        Consult with a general physician to review items flagged as Critical or Attention.
                    </li>
                    <li style={{ marginBottom: '0.5rem', lineHeight: '1.6' }}>
                        Maintain regular hydration (approx 2-3 liters/day) to support kidney and metabolic function.
                    </li>
                    <li style={{ marginBottom: '0.5rem', lineHeight: '1.6' }}>
                        Ensure a balanced diet rich in fiber and consistent sleep schedule (7-8 hours) for baseline health.
                    </li>
                    <li style={{ marginBottom: '0.5rem', lineHeight: '1.6' }}>
                        Monitor for any specific symptoms like fatigue or dizziness and report them to your doctor.
                    </li>
                    <li style={{ marginBottom: '0.5rem', lineHeight: '1.6' }}>
                        Save this report to compare trends with future blood work.
                    </li>
                </ul>
            </div>

            {/* 7. Conclusion */}
            <div style={{ marginBottom: '4rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                <p style={{ fontSize: '0.9rem' }}>
                    * This report is AI-generated for informational purposes only and does not constitute a medical diagnosis. Use this as a companion tool for your doctor visit.
                </p>
            </div>

            {/* Debug: Raw OCR Text */}
            {analysis.raw_text && (
                <div style={{ marginTop: '4rem', padding: '1rem', borderTop: '1px solid var(--border)' }}>
                    <details style={{ cursor: 'pointer', color: 'var(--text-muted)' }}>
                        <summary style={{ fontWeight: '600', fontSize: '0.9rem' }}>Developer Data: View Raw Extracted Text</summary>
                        <pre style={{
                            marginTop: '1rem',
                            whiteSpace: 'pre-wrap',
                            fontSize: '0.75rem',
                            background: '#f1f5f9',
                            padding: '1.5rem',
                            borderRadius: '8px',
                            maxHeight: '400px',
                            overflowY: 'auto',
                            fontFamily: 'monospace'
                        }}>
                            {analysis.raw_text}
                        </pre>
                    </details>
                </div>
            )}
        </div>
    );
};

export default Results;
