/**
 * Data Sources Management Page
 * APIs, scrapers, and external data connections
 */

import { useState, useEffect } from 'react';
import { Database, RefreshCw, Plus, Settings, CheckCircle, XCircle, Clock, Trash2 } from 'lucide-react';
import apiClient from '../api/client';

const sourceTypes = {
  API: { label: 'API', color: 'rgb(59, 130, 246)' },
  SCRAPER: { label: 'Scraper', color: 'rgb(139, 92, 246)' },
  DATABASE: { label: 'Database', color: 'rgb(34, 197, 94)' },
  MANUAL: { label: 'Manual', color: 'rgb(251, 191, 36)' },
};

const defaultSources = [
  {
    id: 'dashboard',
    name: 'Dashboard Input',
    type: 'MANUAL',
    status: 'active',
    description: 'Manual signal input from web dashboard',
    last_sync: new Date().toISOString(),
    signals_count: 0,
  },
  {
    id: 'upload',
    name: 'File Uploads',
    type: 'MANUAL',
    status: 'active',
    description: 'Uploaded documents and files',
    last_sync: new Date().toISOString(),
    signals_count: 0,
  },
];

export default function SourcesPage() {
  const [sources, setSources] = useState(defaultSources);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showAddModal, setShowAddModal] = useState(false);

  useEffect(() => {
    fetchSources();
  }, []);

  const fetchSources = async () => {
    setLoading(true);
    setError(null);
    try {
      // Try to fetch from API, fall back to defaults
      try {
        const data = await apiClient.request('/sources');
        setSources([...defaultSources, ...(data.sources || [])]);
      } catch (e) {
        // API may not exist, use defaults
        setSources(defaultSources);
      }

      // Get stats to update counts
      try {
        const stats = await apiClient.getStats();
        setSources(prev => prev.map(s => {
          if (s.id === 'dashboard' || s.id === 'upload') {
            return { ...s, signals_count: stats.signals || 0 };
          }
          return s;
        }));
      } catch (e) {
        // Ignore stats errors
      }
    } catch (err) {
      setError(err.message || 'Failed to fetch sources');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
            Data Sources
          </h1>
          <p style={{ color: 'rgb(156, 163, 175)' }}>
            Manage APIs, scrapers, and external data connections
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={fetchSources}
            disabled={loading}
            className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm"
            style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(243, 244, 246)' }}
          >
            <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
            Refresh
          </button>
          <button
            onClick={() => setShowAddModal(true)}
            className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm"
            style={{ backgroundColor: 'rgb(139, 92, 246)', color: 'white' }}
          >
            <Plus size={16} />
            Add Source
          </button>
        </div>
      </div>

      {/* Error State */}
      {error && (
        <div
          className="p-4 rounded-lg"
          style={{ backgroundColor: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.3)' }}
        >
          <p style={{ color: 'rgb(248, 113, 113)' }}>{error}</p>
        </div>
      )}

      {/* Loading State */}
      {loading && (
        <div className="flex items-center justify-center py-12">
          <div className="animate-spin w-8 h-8 border-2 border-t-transparent rounded-full" style={{ borderColor: 'rgb(139, 92, 246)', borderTopColor: 'transparent' }} />
        </div>
      )}

      {/* Source Type Legend */}
      <div className="flex items-center gap-4">
        {Object.entries(sourceTypes).map(([key, { label, color }]) => (
          <div key={key} className="flex items-center gap-2">
            <span className="w-3 h-3 rounded-full" style={{ backgroundColor: color }} />
            <span className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>{label}</span>
          </div>
        ))}
      </div>

      {/* Sources Grid */}
      {!loading && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {sources.map((source) => (
            <div
              key={source.id}
              className="rounded-lg p-4"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-3">
                  <div
                    className="w-10 h-10 rounded-lg flex items-center justify-center"
                    style={{ backgroundColor: sourceTypes[source.type]?.color || 'rgb(75, 85, 99)' }}
                  >
                    <Database size={20} style={{ color: 'white' }} />
                  </div>
                  <div>
                    <h3 className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
                      {source.name}
                    </h3>
                    <p className="text-xs" style={{ color: 'rgb(156, 163, 175)' }}>
                      {sourceTypes[source.type]?.label || source.type}
                    </p>
                  </div>
                </div>

                {/* Status */}
                <div className="flex items-center gap-2">
                  {source.status === 'active' && (
                    <span className="flex items-center gap-1 text-xs" style={{ color: 'rgb(74, 222, 128)' }}>
                      <CheckCircle size={14} />
                      Active
                    </span>
                  )}
                  {source.status === 'error' && (
                    <span className="flex items-center gap-1 text-xs" style={{ color: 'rgb(248, 113, 113)' }}>
                      <XCircle size={14} />
                      Error
                    </span>
                  )}
                  {source.status === 'pending' && (
                    <span className="flex items-center gap-1 text-xs" style={{ color: 'rgb(251, 191, 36)' }}>
                      <Clock size={14} />
                      Pending
                    </span>
                  )}
                </div>
              </div>

              <p className="text-sm mt-3" style={{ color: 'rgb(156, 163, 175)' }}>
                {source.description}
              </p>

              <div
                className="flex items-center justify-between mt-4 pt-3 text-xs"
                style={{ borderTop: '1px solid rgb(55, 65, 81)', color: 'rgb(107, 114, 128)' }}
              >
                <span>{source.signals_count || 0} signals</span>
                <span>
                  Last sync: {source.last_sync
                    ? new Date(source.last_sync).toLocaleDateString()
                    : 'Never'}
                </span>
              </div>

              {/* Actions */}
              {source.id !== 'dashboard' && source.id !== 'upload' && (
                <div
                  className="flex items-center gap-2 mt-3 pt-3"
                  style={{ borderTop: '1px solid rgb(55, 65, 81)' }}
                >
                  <button
                    className="flex items-center gap-1 px-3 py-1.5 rounded text-xs"
                    style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(243, 244, 246)' }}
                  >
                    <Settings size={12} />
                    Configure
                  </button>
                  <button
                    className="flex items-center gap-1 px-3 py-1.5 rounded text-xs"
                    style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(243, 244, 246)' }}
                  >
                    <RefreshCw size={12} />
                    Sync Now
                  </button>
                  <button
                    className="flex items-center gap-1 px-3 py-1.5 rounded text-xs ml-auto"
                    style={{ color: 'rgb(248, 113, 113)' }}
                  >
                    <Trash2 size={12} />
                    Remove
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Empty State for Additional Sources */}
      {!loading && sources.length <= 2 && (
        <div
          className="text-center py-8 rounded-lg"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px dashed rgb(55, 65, 81)' }}
        >
          <Database size={48} style={{ color: 'rgb(75, 85, 99)' }} className="mx-auto mb-4" />
          <p style={{ color: 'rgb(156, 163, 175)' }}>No external sources configured</p>
          <p className="text-sm mt-2" style={{ color: 'rgb(107, 114, 128)' }}>
            Add APIs or scrapers to automatically collect data
          </p>
          <button
            onClick={() => setShowAddModal(true)}
            className="mt-4 px-4 py-2 rounded-lg text-sm"
            style={{ backgroundColor: 'rgb(139, 92, 246)', color: 'white' }}
          >
            Add Source
          </button>
        </div>
      )}

      {/* Add Source Modal (placeholder) */}
      {showAddModal && (
        <div
          className="fixed inset-0 flex items-center justify-center z-50"
          style={{ backgroundColor: 'rgba(0, 0, 0, 0.75)' }}
          onClick={() => setShowAddModal(false)}
        >
          <div
            className="rounded-lg p-6 max-w-md w-full mx-4"
            style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            onClick={(e) => e.stopPropagation()}
          >
            <h2 className="text-lg font-semibold mb-4" style={{ color: 'rgb(243, 244, 246)' }}>
              Add Data Source
            </h2>
            <p style={{ color: 'rgb(156, 163, 175)' }}>
              External source configuration coming soon. For now, use the Upload page or Dashboard input.
            </p>
            <button
              onClick={() => setShowAddModal(false)}
              className="mt-4 w-full py-2 rounded-lg text-sm"
              style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(243, 244, 246)' }}
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
