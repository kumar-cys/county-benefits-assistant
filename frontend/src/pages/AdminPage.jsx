import { useState, useEffect } from 'react';
import { getVersions } from '../api/client';
import AdminLogin from '../components/admin/AdminLogin';
import PolicyUpload from '../components/admin/PolicyUpload';
import VersionManager from '../components/admin/VersionManager';
import UnansweredQuestions from '../components/admin/UnansweredQuestions';
import StatsPanel from '../components/admin/StatsPanel';

/**
 * AdminPage — Admin dashboard with policy management, stats, and unanswered questions.
 * Auto-redirects to login on 401 (expired token).
 */
export default function AdminPage() {
  const [token, setToken] = useState(localStorage.getItem('admin_token'));
  const [refreshKey, setRefreshKey] = useState(0);
  const [activePolicy, setActivePolicy] = useState(null);

  const handleLogin = (accessToken) => {
    setToken(accessToken);
    localStorage.setItem('admin_token', accessToken);
  };

  const handleLogout = () => {
    setToken(null);
    localStorage.removeItem('admin_token');
  };

  // Auto-logout on 401 from any API call
  useEffect(() => {
    const handleAuthError = (event) => {
      if (event.detail?.status === 401) {
        handleLogout();
      }
    };
    window.addEventListener('auth-error', handleAuthError);
    return () => window.removeEventListener('auth-error', handleAuthError);
  }, []);

  // Fetch active policy info
  useEffect(() => {
    async function fetchActivePolicy() {
      if (!token) return;
      try {
        const versions = await getVersions();
        const active = versions?.find((v) => v.status === 'active');
        setActivePolicy(active || null);
      } catch {
        setActivePolicy(null);
      }
    }
    fetchActivePolicy();
  }, [token, refreshKey]);

  if (!token) {
    return <AdminLogin onLogin={handleLogin} />;
  }

  return (
    <div className="h-full overflow-y-auto">
      {/* Header */}
      <div className="border-b px-6 py-4 flex items-center justify-between"
        style={{ borderColor: 'var(--border-glass)', background: 'var(--bg-secondary)' }}
      >
        <div>
          <h1 className="text-lg font-semibold" style={{ color: 'var(--text-primary)' }}>
            Admin Dashboard
          </h1>
          <p className="text-xs mt-0.5" style={{ color: 'var(--text-muted)' }}>
            Manage policies, view analytics, and monitor unanswered questions
          </p>
        </div>
        <div className="flex items-center gap-4">
          {/* Active policy indicator */}
          {activePolicy ? (
            <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-lg"
              style={{ background: 'var(--success-soft)', border: '1px solid rgba(34, 197, 94, 0.2)' }}
            >
              <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
              <span className="text-xs font-medium" style={{ color: 'var(--success)' }}>
                Active: {activePolicy.version_label}
              </span>
              <span className="text-xs" style={{ color: 'var(--text-muted)' }}>
                ({activePolicy.chunk_count} chunks)
              </span>
            </div>
          ) : (
            <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-lg"
              style={{ background: 'var(--warning-soft)', border: '1px solid var(--warning-border)' }}
            >
              <div className="w-2 h-2 rounded-full bg-amber-400" />
              <span className="text-xs font-medium" style={{ color: 'var(--warning)' }}>
                No active policy
              </span>
            </div>
          )}
          <button onClick={handleLogout} className="btn-ghost text-sm">
            Sign Out
          </button>
        </div>
      </div>

      {/* Dashboard content */}
      <div className="p-6 space-y-6 max-w-6xl mx-auto">
        {/* Stats */}
        <StatsPanel token={token} />

        {/* Upload + Versions side by side on large screens */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <PolicyUpload
            token={token}
            onUploadComplete={() => setRefreshKey(k => k + 1)}
          />
          <VersionManager token={token} refreshKey={refreshKey} />
        </div>

        {/* Unanswered questions */}
        <UnansweredQuestions token={token} />
      </div>
    </div>
  );
}
