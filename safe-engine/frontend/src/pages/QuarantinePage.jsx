/**
 * Quarantine / Sandbox Page
 * Content isolation and safety review
 */

import { useState, useEffect } from 'react';
import { Shield, AlertTriangle, CheckCircle, XCircle, Eye, Trash2, RefreshCw } from 'lucide-react';
import apiClient from '../api/client';

const threatLevels = {
  CRITICAL: { label: 'Critical', color: 'rgb(239, 68, 68)', bgColor: 'rgba(239, 68, 68, 0.2)' },
  HIGH: { label: 'High', color: 'rgb(249, 115, 22)', bgColor: 'rgba(249, 115, 22, 0.2)' },
  MEDIUM: { label: 'Medium', color: 'rgb(251, 191, 36)', bgColor: 'rgba(251, 191, 36, 0.2)' },
  LOW: { label: 'Low', color: 'rgb(156, 163, 175)', bgColor: 'rgba(156, 163, 175, 0.2)' },
};

const threatTypes = {
  MALICIOUS_CONTENT: 'Malicious Content',
  PII_DETECTED: 'PII Detected',
  DUAL_USE: 'Dual-Use Risk',
  UNVERIFIED_SOURCE: 'Unverified Source',
  POTENTIAL_HARM: 'Potential Harm',
};

export default function QuarantinePage() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedItem, setSelectedItem] = useState(null);
  const [filterLevel, setFilterLevel] = useState('all');

  useEffect(() => {
    fetchQuarantinedItems();
  }, []);

  const fetchQuarantinedItems = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiClient.request('/quarantine');
      setItems(data.items || []);
    } catch (err) {
      // API may not exist yet
      setItems([]);
    } finally {
      setLoading(false);
    }
  };

  const approveItem = async (itemId) => {
    try {
      await apiClient.request(`/quarantine/${itemId}/approve`, { method: 'POST' });
      setItems(prev => prev.filter(i => i.id !== itemId));
      setSelectedItem(null);
    } catch (err) {
      setError(err.message || 'Failed to approve item');
    }
  };

  const rejectItem = async (itemId) => {
    try {
      await apiClient.request(`/quarantine/${itemId}/reject`, { method: 'POST' });
      setItems(prev => prev.filter(i => i.id !== itemId));
      setSelectedItem(null);
    } catch (err) {
      setError(err.message || 'Failed to reject item');
    }
  };

  const filteredItems = items.filter(item => {
    if (filterLevel === 'all') return true;
    return item.threat_level === filterLevel;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
            Quarantine / Sandbox
          </h1>
          <p style={{ color: 'rgb(156, 163, 175)' }}>
            Content isolation and safety review before processing
          </p>
        </div>
        <button
          onClick={fetchQuarantinedItems}
          disabled={loading}
          className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm"
          style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(243, 244, 246)' }}
        >
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
          Refresh
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4">
        {Object.entries(threatLevels).map(([level, config]) => {
          const count = items.filter(i => i.threat_level === level).length;
          return (
            <div
              key={level}
              className="rounded-lg p-4 cursor-pointer"
              style={{
                backgroundColor: filterLevel === level ? config.bgColor : 'rgb(31, 41, 55)',
                border: `1px solid ${filterLevel === level ? config.color : 'rgb(55, 65, 81)'}`
              }}
              onClick={() => setFilterLevel(filterLevel === level ? 'all' : level)}
            >
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded-full" style={{ backgroundColor: config.color }} />
                <span className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>{config.label}</span>
              </div>
              <p className="text-2xl font-bold mt-2" style={{ color: config.color }}>
                {count}
              </p>
            </div>
          );
        })}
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
          <div className="animate-spin w-8 h-8 border-2 border-t-transparent rounded-full" style={{ borderColor: 'rgb(239, 68, 68)', borderTopColor: 'transparent' }} />
        </div>
      )}

      {/* Empty State */}
      {!loading && filteredItems.length === 0 && (
        <div
          className="text-center py-12 rounded-lg"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <Shield size={48} style={{ color: 'rgb(74, 222, 128)' }} className="mx-auto mb-4" />
          <p style={{ color: 'rgb(74, 222, 128)' }}>All clear!</p>
          <p className="text-sm mt-2" style={{ color: 'rgb(156, 163, 175)' }}>
            No content currently in quarantine
          </p>
        </div>
      )}

      {/* Quarantine Items */}
      {!loading && filteredItems.length > 0 && (
        <div className="space-y-3">
          {filteredItems.map((item) => (
            <div
              key={item.id}
              className="rounded-lg overflow-hidden"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            >
              <div className="p-4">
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-3">
                    <AlertTriangle
                      size={20}
                      style={{ color: threatLevels[item.threat_level]?.color || 'rgb(156, 163, 175)' }}
                      className="mt-0.5"
                    />
                    <div>
                      <div className="flex items-center gap-2">
                        <span
                          className="px-2 py-0.5 rounded text-xs"
                          style={{
                            backgroundColor: threatLevels[item.threat_level]?.bgColor,
                            color: threatLevels[item.threat_level]?.color
                          }}
                        >
                          {threatLevels[item.threat_level]?.label || item.threat_level}
                        </span>
                        <code className="text-xs" style={{ color: 'rgb(96, 165, 250)' }}>
                          {item.id?.slice(0, 8)}
                        </code>
                      </div>
                      <p className="mt-2 text-sm" style={{ color: 'rgb(243, 244, 246)' }}>
                        {item.content?.slice(0, 200)}...
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => setSelectedItem(selectedItem === item.id ? null : item.id)}
                      className="p-2 rounded hover:bg-gray-700"
                      style={{ color: 'rgb(156, 163, 175)' }}
                    >
                      <Eye size={16} />
                    </button>
                  </div>
                </div>

                {/* Threat Details */}
                <div className="flex flex-wrap gap-2 mt-3">
                  {item.threat_types?.map((type) => (
                    <span
                      key={type}
                      className="px-2 py-1 rounded text-xs"
                      style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(156, 163, 175)' }}
                    >
                      {threatTypes[type] || type}
                    </span>
                  ))}
                </div>

                <div className="flex items-center gap-4 mt-3 text-xs" style={{ color: 'rgb(107, 114, 128)' }}>
                  <span>Source: {item.source || 'Unknown'}</span>
                  <span>Quarantined: {item.quarantined_at ? new Date(item.quarantined_at).toLocaleString() : 'N/A'}</span>
                </div>
              </div>

              {/* Expanded View */}
              {selectedItem === item.id && (
                <div
                  className="px-4 py-4"
                  style={{ backgroundColor: 'rgb(17, 24, 39)', borderTop: '1px solid rgb(55, 65, 81)' }}
                >
                  <h4 className="font-medium mb-2" style={{ color: 'rgb(243, 244, 246)' }}>
                    Full Content
                  </h4>
                  <pre
                    className="text-sm whitespace-pre-wrap p-3 rounded"
                    style={{ backgroundColor: 'rgb(31, 41, 55)', color: 'rgb(156, 163, 175)' }}
                  >
                    {item.content}
                  </pre>

                  {item.analysis && (
                    <div className="mt-4">
                      <h4 className="font-medium mb-2" style={{ color: 'rgb(243, 244, 246)' }}>
                        Analysis
                      </h4>
                      <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
                        {item.analysis}
                      </p>
                    </div>
                  )}

                  {/* Actions */}
                  <div className="flex items-center gap-3 mt-4">
                    <button
                      onClick={() => approveItem(item.id)}
                      className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm"
                      style={{ backgroundColor: 'rgb(34, 197, 94)', color: 'white' }}
                    >
                      <CheckCircle size={16} />
                      Approve & Process
                    </button>
                    <button
                      onClick={() => rejectItem(item.id)}
                      className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm"
                      style={{ backgroundColor: 'rgb(239, 68, 68)', color: 'white' }}
                    >
                      <XCircle size={16} />
                      Reject & Delete
                    </button>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Info Panel */}
      <div
        className="rounded-lg p-4"
        style={{ backgroundColor: 'rgba(139, 92, 246, 0.1)', border: '1px solid rgba(139, 92, 246, 0.3)' }}
      >
        <h3 className="font-medium mb-2" style={{ color: 'rgb(167, 139, 250)' }}>
          About Quarantine
        </h3>
        <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
          Content is automatically quarantined when it contains potential threats, PII,
          malicious patterns, or comes from unverified sources. Review each item carefully
          before approving for processing.
        </p>
      </div>
    </div>
  );
}
