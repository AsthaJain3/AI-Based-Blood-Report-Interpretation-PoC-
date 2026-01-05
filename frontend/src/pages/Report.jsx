import React, { useEffect } from 'react';
import { useLocation, useNavigate, Link } from 'react-router-dom';
import Results from '../components/Results.jsx';
import Comparison from '../components/Comparison.jsx';
import BiomarkerVisualOverview from '../components/BiomarkerVisualOverview.jsx';
import { ArrowLeft, AlertTriangle } from 'lucide-react';

const Report = () => {
    const location = useLocation();
    const navigate = useNavigate();
    const data = location.state?.result;

    useEffect(() => {
        if (!data) {
            navigate('/');
        }
    }, [data, navigate]);

    if (!data) return null;

    const { analysis, filename } = data;

    return (
        <div style={{ paddingBottom: '4rem', background: 'var(--background)', minHeight: '100vh' }}>
            <nav className="navbar" style={{ position: 'sticky', top: 0, zIndex: 50, background: 'rgba(255,255,255,0.95)', backdropFilter: 'blur(10px)' }}>
                <div className="container" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: 0 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                        <div className="logo-text" style={{ fontSize: '1.25rem' }}>BloodDecoder</div>
                        <div style={{ height: '20px', width: '1px', background: 'var(--border)' }}></div>
                        <div style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>{filename}</div>
                    </div>
                    <Link to="/" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', textDecoration: 'none', color: 'var(--text-muted)', fontWeight: '600', fontSize: '0.9rem' }}>
                        <ArrowLeft size={16} />
                        Back
                    </Link>
                </div>
            </nav>

            <div className="container">
                {/* Mandatory Disclaimer */}
                <div style={{
                    background: '#fff7ed',
                    border: '1px solid #ffedd5',
                    color: '#9a3412',
                    padding: '1rem',
                    borderRadius: '8px',
                    marginTop: '2rem',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '1rem',
                    fontSize: '0.9rem'
                }}>
                    <AlertTriangle size={20} />
                    <strong>DISCLAIMER:</strong> This analysis is for educational purposes only and is not a medical diagnosis. Please consult a healthcare professional for medical advice.
                </div>

                <Comparison comparisonText={analysis.comparison} />

                <Results analysis={analysis} filename={filename} />

                {/* New Visual Overview Section */}
                <BiomarkerVisualOverview biomarkers={analysis.biomarkers} />

                {/* Debug Info Section */}
                {analysis.debug_logs && analysis.debug_logs.length > 0 && (
                    <div style={{ marginTop: '3rem', borderTop: '1px solid var(--border)', paddingTop: '2rem' }}>
                        <details>
                            <summary style={{ cursor: 'pointer', fontWeight: 'bold', color: 'var(--text-muted)' }}>
                                Show Debug Logs
                            </summary>
                            <div style={{
                                marginTop: '1rem',
                                background: '#1e1e1e',
                                color: '#d4d4d4',
                                padding: '1rem',
                                borderRadius: '8px',
                                overflowX: 'auto',
                                fontFamily: 'monospace',
                                fontSize: '0.8rem',
                                maxHeight: '500px',
                                overflowY: 'auto'
                            }}>
                                {analysis.debug_logs.map((log, i) => (
                                    <pre key={i} style={{ margin: 0, whiteSpace: 'pre-wrap', borderBottom: '1px solid #333', paddingBottom: '0.5rem', marginBottom: '0.5rem' }}>
                                        {log}
                                    </pre>
                                ))}
                            </div>
                        </details>
                    </div>
                )}

                <div style={{ textAlign: 'center', marginTop: '3rem' }}>
                    <button onClick={() => navigate('/')} className="btn-primary" style={{ padding: '1rem 2rem' }}>
                        Upload Another Report
                    </button>
                </div>
            </div>
        </div>
    );
};

export default Report;
