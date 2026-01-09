import React, { useState, useRef } from 'react';
import { Upload as UploadIcon, FileText, Loader2, AlertCircle } from 'lucide-react';
import { uploadReport } from '../services/api';

const Upload = ({ onAnalysisComplete }) => {
    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const fileInputRef = useRef(null);

    const handleFileChange = (e) => {
        const selected = e.target.files[0];
        if (selected) {
            // Basic validation
            if (!['application/pdf', 'image/jpeg', 'image/png'].includes(selected.type) &&
                !selected.name.match(/\.(pdf|jpg|jpeg|png)$/i)) {
                setError('Only PDF, JPG, and PNG files are supported.');
                return;
            }
            setFile(selected);
            setError(null);
        }
    };

    const handleUpload = async () => {
        if (!file) return;
        setLoading(true);
        setError(null);
        try {
            const data = await uploadReport(file);
            onAnalysisComplete(data);
        } catch (err) {
            setError("Failed to analyze report. Ensure back-end is running.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="card" style={{ maxWidth: '500px', margin: '0 auto', textAlign: 'center' }}>
            <div
                className="upload-area"
                style={{
                    border: '2px dashed var(--border)',
                    borderRadius: '12px',
                    padding: '2rem',
                    cursor: 'pointer',
                    background: 'rgba(var(--primary), 0.05)'
                }}
                onClick={() => fileInputRef.current.click()}
            >
                <input
                    type="file"
                    ref={fileInputRef}
                    onChange={handleFileChange}
                    style={{ display: 'none' }}
                    accept=".pdf,.jpg,.jpeg,.png"
                />

                {file ? (
                    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem' }}>
                        <FileText size={48} color="var(--primary)" />
                        <h3>{file.name}</h3>
                        <p style={{ color: 'var(--text-muted)' }}>Ready to analyze</p>
                    </div>
                ) : (
                    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem' }}>
                        <UploadIcon size={48} color="var(--text-muted)" />
                        <h3>Click to Upload Report</h3>
                        <p style={{ color: 'var(--text-muted)' }}>PDF, JPG, or PNG (Max 10MB)</p>
                    </div>
                )}
            </div>

            {error && (
                <div style={{ marginTop: '1rem', color: 'var(--danger)', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}>
                    <AlertCircle size={16} />
                    <span>{error}</span>
                </div>
            )}

            <button
                className="btn-primary"
                style={{ marginTop: '1.5rem', width: '100%', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '0.5rem' }}
                onClick={handleUpload}
                disabled={!file || loading}
            >
                {loading ? (
                    <>
                        <Loader2 className="spin" size={20} /> Analyzing...
                    </>
                ) : (
                    "Analyze Report"
                )}
            </button>
            <style>{`
                .spin { animation: spin 1s linear infinite; }
                @keyframes spin { 100% { transform: rotate(360deg); } }
            `}</style>
        </div>
    );
};

export default Upload;
