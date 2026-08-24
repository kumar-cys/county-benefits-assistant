import { useState, useEffect } from 'react';
import { getVersions, activateVersion } from '../../api/client';

/**
 * VersionManager — Table of policy versions with activate action.
 */
export default function VersionManager({ token, refreshKey }) {
  const [versions, setVersions] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchVersions = async () => {
    setLoading(true);
    try {
      const data = await getVersions();
      setVersions(data);
    } catch (err) {
      console.error('Failed to fetch versions:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchVersions();
  }, [refreshKey]);

  const handleActivate = async (versionId) => {
    try {
      await activateVersion(versionId, token);
      fetchVersions();
    } catch (err) {
      console.error('Failed to activate version:', err);
    }
  };

  if (loading) {
    return (
      <div className="glass-card p-6 rounded-2xl">
        <div className="skeleton h-6 w-48 mb-4" />
        <div className="space-y-3">
          {[1, 2, 3].map(i => <div key={i} className="skeleton h-12 w-full" />)}
        </div>
      </div>
    );
  }

  return (
    <div className="glass-card rounded-2xl overflow-hidden animate-fade-in-up">
      <div className="p-4 border-b" style={{ borderColor: 'var(--border-glass)' }}>
        <h3 className="text-base font-semibold" style={{ color: 'var(--text-primary)' }}>
          Policy Versions
        </h3>
      </div>

      {versions.length === 0 ? (
        <div className="p-8 text-center">
          <p className="text-sm" style={{ color: 'var(--text-muted)' }}>
            No policy versions uploaded yet
          </p>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b" style={{ borderColor: 'var(--border-glass)' }}>
                <th className="text-left px-4 py-3 font-medium" style={{ color: 'var(--text-muted)' }}>Version</th>
                <th className="text-left px-4 py-3 font-medium" style={{ color: 'var(--text-muted)' }}>Effective Date</th>
                <th className="text-left px-4 py-3 font-medium" style={{ color: 'var(--text-muted)' }}>Chunks</th>
                <th className="text-left px-4 py-3 font-medium" style={{ color: 'var(--text-muted)' }}>Status</th>
                <th className="text-left px-4 py-3 font-medium" style={{ color: 'var(--text-muted)' }}>Uploaded</th>
                <th className="text-right px-4 py-3 font-medium" style={{ color: 'var(--text-muted)' }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {versions.map((v) => (
                <tr key={v.id} className="border-b transition-colors duration-150"
                  style={{ borderColor: 'var(--border-glass)' }}
                  onMouseEnter={(e) => e.currentTarget.style.background = 'var(--bg-glass)'}
                  onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}
                >
                  <td className="px-4 py-3 font-medium" style={{ color: 'var(--text-primary)' }}>
                    {v.version_label}
                  </td>
                  <td className="px-4 py-3" style={{ color: 'var(--text-secondary)' }}>
                    {v.effective_date || '—'}
                  </td>
                  <td className="px-4 py-3" style={{ color: 'var(--text-secondary)' }}>
                    {v.chunk_count}
                  </td>
                  <td className="px-4 py-3">
                    {v.status === 'active' ? (
                      <span className="badge-success">Active</span>
                    ) : (
                      <span className="badge" style={{ background: 'rgba(100, 116, 139, 0.1)', color: 'var(--text-muted)', border: '1px solid rgba(100, 116, 139, 0.2)' }}>
                        Archived
                      </span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-xs" style={{ color: 'var(--text-muted)' }}>
                    {new Date(v.created_at).toLocaleDateString()}
                  </td>
                  <td className="px-4 py-3 text-right">
                    {v.status !== 'active' && (
                      <button
                        onClick={() => handleActivate(v.id)}
                        className="btn-ghost text-xs"
                        style={{ color: 'var(--accent)' }}
                      >
                        Activate
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
