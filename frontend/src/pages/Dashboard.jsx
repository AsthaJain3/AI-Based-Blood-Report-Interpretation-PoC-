import React from 'react';
import { useNavigate } from 'react-router-dom';
import Upload from '../components/Upload.jsx';
import { Activity } from 'lucide-react';

const Dashboard = () => {
    const navigate = useNavigate();

    const handleAnalysisComplete = (data) => {
        navigate('/report', { state: { result: data } });
    };

    return (
        <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
            {/* Navbar */}
            <nav className="navbar">
                <div className="container" style={{ display: 'flex', justifyContent: 'space-between', padding: 0 }}>
                    <div className="logo-text" style={{ fontSize: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <Activity /> BloodDecoder
                    </div>
                </div>
            </nav>

            {/* Hero Section */}
            <div className="container" style={{ flex: 1, paddingTop: '4rem', paddingBottom: '4rem' }}>
                <div style={{ textAlign: 'center', marginBottom: '4rem' }}>
                    <h1 style={{
                        fontSize: '3.5rem',
                        lineHeight: 1.1,
                        marginBottom: '1.5rem',
                        color: 'var(--text-main)',
                        letterSpacing: '-0.03em'
                    }}>
                        Understand your <span style={{ color: 'var(--primary)' }}>blood health</span> <br /> in seconds.
                    </h1>
                    <p style={{
                        fontSize: '1.25rem',
                        color: 'var(--text-muted)',
                        maxWidth: '700px',
                        margin: '0 auto 2.5rem auto',
                        lineHeight: 1.6
                    }}>
                        Upload your PDF blood report and get an instant AI-powered analysis.
                        We decode complex medical terms into plain English.
                    </p>
                </div>

                {/* Upload Section */}
                <div style={{ maxWidth: '600px', margin: '0 auto', position: 'relative' }}>
                    <div style={{
                        position: 'absolute',
                        top: '-20px',
                        left: '-20px',
                        right: '-20px',
                        bottom: '-20px',
                        background: 'linear-gradient(135deg, rgba(2, 132, 199, 0.1), rgba(16, 185, 129, 0.1))',
                        filter: 'blur(40px)',
                        borderRadius: '50%',
                        zIndex: -1
                    }} />
                    <Upload onAnalysisComplete={handleAnalysisComplete} />
                </div>

                {/* Features Grid */}
                <div style={{ marginTop: '6rem', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '2rem' }}>
                    <div className="card" style={{ padding: '2rem' }}>
                        <div style={{ width: '48px', height: '48px', background: '#e0f2fe', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '1rem' }}>
                            <Activity color="var(--primary)" />
                        </div>
                        <h3 style={{ fontSize: '1.25rem', marginBottom: '0.5rem' }}>Complete Analysis</h3>
                        <p style={{ color: 'var(--text-muted)' }}>We extract and analyze over 40+ common biomarkers including CBC, Metabolic, and Lipid panels.</p>
                    </div>
                    <div className="card" style={{ padding: '2rem' }}>
                        <div style={{ width: '48px', height: '48px', background: '#dcfce7', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '1rem' }}>
                            <Activity color="var(--success)" />
                        </div>
                        <h3 style={{ fontSize: '1.25rem', marginBottom: '0.5rem' }}>Secure & Private</h3>
                        <p style={{ color: 'var(--text-muted)' }}>Your data is processed locally in memory for analysis and never stored permanently on our servers.</p>
                    </div>
                    <div className="card" style={{ padding: '2rem' }}>
                        <div style={{ width: '48px', height: '48px', background: '#fff7ed', borderRadius: '12px', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '1rem' }}>
                            <Activity color="var(--warning)" />
                        </div>
                        <h3 style={{ fontSize: '1.25rem', marginBottom: '0.5rem' }}>Plain English</h3>
                        <p style={{ color: 'var(--text-muted)' }}>Advanced AI explains every standard and abnormal result in simple terms you can actually understand.</p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
