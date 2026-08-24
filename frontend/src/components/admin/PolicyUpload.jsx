import { useState, useRef } from 'react';
import { uploadPolicy } from '../../api/client';

/**
 * PolicyUpload — Drag-and-drop PDF upload with progress and status.
 */
export default function PolicyUpload({ token, onUploadComplete }) {
  const [file, setFile] = useState(null);
  const [versionLabel, setVersionLabel] = useState('');
  const [effectiveDate, setEffectiveDate] = useState('');
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef(null);

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile && droppedFile.type === 'application/pdf') {
      setFile(droppedFile);
      setError('');
    } else {
      setError('Please upload a PDF file');
    }
  };

  const handleFileSelect = (e) => {
    const selected = e.target.files[0];
    if (selected) {
      setFile(selected);
      setError('');
    }
  };

  const handleUpload = async () => {
    if (!file || !versionLabel.trim()) return;
    setUploading(true);
    setError('');
    setResult(null);

    try {
      const data = await uploadPolicy(file, versionLabel.trim(), effectiveDate || null, token);
      setResult(data);
      setFile(null);
      setVersionLabel('');
      setEffectiveDate('');
      if (onUploadComplete) onUploadComplete();
    } catch (err) {
      setError(err.message || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="glass-card p-6 rounded-2xl animate-fade-in-up">
      <h3 className="text-base font-semibold mb-4" style={{ color: 'var(--text-primary)' }}>
        Upload Policy Document
      </h3>

      {/* Drop zone */}
      <div
        onDrop={handleDrop}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onClick={() => fileInputRef.current?.click()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200 ${
          dragOver ? 'border-teal-400/50 bg-teal-400/5' : ''
        }`}
        style={!dragOver ? { borderColor: 'var(--border-glass)' } : {}}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf"
          onChange={handleFileSelect}
          className="hidden"
        />
        {file ? (
          <div className="flex items-center justify-center gap-3">
            <svg className="w-8 h-8 text-teal-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
            </svg>
            <div className="text-left">
              <p className="text-sm font-medium" style={{ color: 'var(--text-primary)' }}>{file.name}</p>
              <p className="text-xs" style={{ color: 'var(--text-muted)' }}>
                {(file.size / 1024 / 1024).toFixed(2)} MB
              </p>
            </div>
          </div>
        ) : (
          <>
            <svg className="w-10 h-10 mx-auto mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1}
              style={{ color: 'var(--text-muted)' }}
            >
              <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" />
            </svg>
            <p className="text-sm font-medium" style={{ color: 'var(--text-secondary)' }}>
              Drop a PDF here, or click to browse
            </p>
            <p className="text-xs mt-1" style={{ color: 'var(--text-muted)' }}>
              Only PDF files are accepted
            </p>
          </>
        )}
      </div>

      {/* Metadata fields */}
      <div className="grid grid-cols-2 gap-4 mt-4">
        <div>
          <label className="block text-xs font-medium mb-1.5" style={{ color: 'var(--text-secondary)' }}>
            Version Label *
          </label>
          <input
            type="text"
            value={versionLabel}
            onChange={(e) => setVersionLabel(e.target.value)}
            className="input-field"
            placeholder="e.g., 2026-Q1"
          />
        </div>
        <div>
          <label className="block text-xs font-medium mb-1.5" style={{ color: 'var(--text-secondary)' }}>
            Effective Date
          </label>
          <input
            type="date"
            value={effectiveDate}
            onChange={(e) => setEffectiveDate(e.target.value)}
            className="input-field"
          />
        </div>
      </div>

      {/* Upload button */}
      <button
        onClick={handleUpload}
        disabled={!file || !versionLabel.trim() || uploading}
        className="btn-primary w-full justify-center mt-4"
      >
        {uploading ? (
          <>
            <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
            Processing PDF...
          </>
        ) : (
          'Upload & Process'
        )}
      </button>

      {/* Result */}
      {result && (
        <div className="mt-4 p-3 rounded-xl border animate-fade-in"
          style={{ background: 'var(--success-soft)', borderColor: 'rgba(34, 197, 94, 0.2)' }}
        >
          <p className="text-sm font-medium text-green-400">✓ Upload successful!</p>
          <p className="text-xs mt-1" style={{ color: 'var(--text-secondary)' }}>
            Version "{result.version_label}" created with {result.chunks_created} chunks. Status: {result.status}
          </p>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="mt-4 p-3 rounded-xl border animate-fade-in"
          style={{ background: 'rgba(239, 68, 68, 0.1)', borderColor: 'rgba(239, 68, 68, 0.2)' }}
        >
          <p className="text-sm text-red-400">{error}</p>
        </div>
      )}
    </div>
  );
}
