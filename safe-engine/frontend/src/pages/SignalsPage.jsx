/**
 * Signals Master List Page
 * Connected to real API - no dummy data
 */

import React, { useState, useEffect } from 'react';
import { Search, Filter, Download, ChevronDown, ChevronRight, AlertTriangle, ExternalLink } from 'lucide-react';
import apiClient from '../api/client';

const siloColors = {
  Q1: { bg: 'rgb(59, 130, 246)', text: 'white' },
  Q2: { bg: 'rgb(139, 92, 246)', text: 'white' },
  Q3: { bg: 'rgb(34, 197, 94)', text: 'white' },
  Q4: { bg: 'rgb(239, 68, 68)', text: 'white' },
  Q5: { bg: 'rgb(249, 115, 22)', text: 'white' },
  Q6: { bg: 'rgb(6, 182, 212)', text: 'white' },
};

const confidenceColors = {
  HIGH: 'rgb(34, 197, 94)',
  MEDIUM: 'rgb(251, 191, 36)',
  LOW: 'rgb(156, 163, 175)'
};

export default function SignalsPage() {
  const [signals, setSignals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({
    search: '',
    silos: [],
    confidence: [],
    status: []
  });
  const [expandedSignal, setExpandedSignal] = useState(null);
  const [showFilters, setShowFilters] = useState(false);

  useEffect(() => {
    fetchSignals();
  }, []);

  const fetchSignals = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiClient.getSignals();
      setSignals(data.signals || []);
    } catch (err) {
      setError(err.message || 'Failed to fetch signals');
      setSignals([]);
    } finally {
      setLoading(false);
    }
  };

  const filteredSignals = signals.filter(signal => {
    if (filters.search && !signal.external_id?.toLowerCase().includes(filters.search.toLowerCase()) &&
        !signal.original_content?.toLowerCase().includes(filters.search.toLowerCase())) {
      return false;
    }
    return true;
  });

  const toggleSignalExpand = (signalId) => {
    setExpandedSignal(expandedSignal === signalId ? null : signalId);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>Signals</h1>
          <p style={{ color: 'rgb(156, 163, 175)' }}>Master intelligence feed from all sources</p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => setShowFilters(!showFilters)}
            className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm"
            style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(243, 244, 246)' }}
          >
            <Filter size={16} />
            Filters
          </button>
          <button
            className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm"
            style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(243, 244, 246)' }}
          >
            <Download size={16} />
            Export
          </button>
        </div>
      </div>

      {/* Search */}
      <div className="relative">
        <Search
          className="absolute left-3 top-1/2 transform -translate-y-1/2"
          size={20}
          style={{ color: 'rgb(156, 163, 175)' }}
        />
        <input
          type="text"
          placeholder="Search signals by ID or content..."
          value={filters.search}
          onChange={(e) => setFilters({ ...filters, search: e.target.value })}
          className="w-full pl-10 pr-4 py-3 rounded-lg text-sm"
          style={{
            backgroundColor: 'rgb(31, 41, 55)',
            border: '1px solid rgb(55, 65, 81)',
            color: 'rgb(243, 244, 246)'
          }}
        />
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

      {/* Empty State */}
      {!loading && !error && filteredSignals.length === 0 && (
        <div
          className="text-center py-12 rounded-lg"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <p style={{ color: 'rgb(156, 163, 175)' }}>No signals found</p>
          <p className="text-sm mt-2" style={{ color: 'rgb(107, 114, 128)' }}>
            Upload data or process content to create signals
          </p>
        </div>
      )}

      {/* Signals Table */}
      {!loading && filteredSignals.length > 0 && (
        <div
          className="rounded-lg overflow-hidden"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <table className="w-full">
            <thead>
              <tr style={{ borderBottom: '1px solid rgb(55, 65, 81)' }}>
                <th className="text-left px-4 py-3 text-sm font-medium" style={{ color: 'rgb(156, 163, 175)' }}>ID</th>
                <th className="text-left px-4 py-3 text-sm font-medium" style={{ color: 'rgb(156, 163, 175)' }}>Content</th>
                <th className="text-left px-4 py-3 text-sm font-medium" style={{ color: 'rgb(156, 163, 175)' }}>Silos</th>
                <th className="text-left px-4 py-3 text-sm font-medium" style={{ color: 'rgb(156, 163, 175)' }}>Status</th>
                <th className="text-left px-4 py-3 text-sm font-medium" style={{ color: 'rgb(156, 163, 175)' }}>Date</th>
                <th className="px-4 py-3"></th>
              </tr>
            </thead>
            <tbody>
              {filteredSignals.map((signal) => (
                <React.Fragment key={signal.external_id || signal.id}>
                  <tr
                    className="cursor-pointer hover:bg-gray-700/30"
                    style={{ borderBottom: '1px solid rgb(55, 65, 81)' }}
                    onClick={() => toggleSignalExpand(signal.id)}
                  >
                    <td className="px-4 py-3">
                      <code className="text-xs" style={{ color: 'rgb(96, 165, 250)' }}>
                        {signal.external_id || signal.id?.slice(0, 8)}
                      </code>
                    </td>
                    <td className="px-4 py-3">
                      <p className="text-sm truncate max-w-md" style={{ color: 'rgb(243, 244, 246)' }}>
                        {signal.original_content?.slice(0, 100)}...
                      </p>
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex gap-1">
                        {signal.silo_classifications?.map((silo) => (
                          <span
                            key={silo}
                            className="px-2 py-0.5 rounded text-xs font-medium"
                            style={{
                              backgroundColor: siloColors[silo]?.bg || 'rgb(75, 85, 99)',
                              color: siloColors[silo]?.text || 'white'
                            }}
                          >
                            {silo}
                          </span>
                        )) || <span style={{ color: 'rgb(107, 114, 128)' }}>-</span>}
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <span
                        className="px-2 py-1 rounded text-xs"
                        style={{
                          backgroundColor: signal.status === 'operational' ? 'rgba(34, 197, 94, 0.2)' : 'rgba(251, 191, 36, 0.2)',
                          color: signal.status === 'operational' ? 'rgb(74, 222, 128)' : 'rgb(251, 191, 36)'
                        }}
                      >
                        {signal.status || 'pending'}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
                      {signal.ingested_at ? new Date(signal.ingested_at).toLocaleDateString() : '-'}
                    </td>
                    <td className="px-4 py-3">
                      {expandedSignal === signal.id ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
                    </td>
                  </tr>

                  {/* Expanded Detail */}
                  {expandedSignal === signal.id && (
                    <tr>
                      <td colSpan={6} className="px-4 py-4" style={{ backgroundColor: 'rgb(17, 24, 39)' }}>
                        <div className="grid grid-cols-2 gap-6">
                          {/* Source Information */}
                          <div>
                            <h4 className="font-medium mb-2" style={{ color: 'rgb(139, 92, 246)' }}>Source</h4>
                            <div className="space-y-2 text-sm">
                              <div className="flex justify-between">
                                <span style={{ color: 'rgb(156, 163, 175)' }}>Channel</span>
                                <span style={{ color: 'rgb(243, 244, 246)' }}>{signal.source_channel || 'Unknown'}</span>
                              </div>
                              <div className="flex justify-between">
                                <span style={{ color: 'rgb(156, 163, 175)' }}>Trust Chain</span>
                                <span style={{ color: signal.trust_verified ? 'rgb(74, 222, 128)' : 'rgb(251, 191, 36)' }}>
                                  {signal.trust_verified ? 'Verified' : 'Unverified'}
                                </span>
                              </div>
                            </div>
                          </div>

                          {/* Lethality Markers */}
                          <div>
                            <h4 className="font-medium mb-2" style={{ color: 'rgb(239, 68, 68)' }}>
                              Lethality Markers
                            </h4>
                            {signal.lethality_markers?.length > 0 ? (
                              <div className="space-y-1">
                                {signal.lethality_markers.map((marker, idx) => (
                                  <div key={idx} className="flex items-center gap-2 text-sm">
                                    <AlertTriangle size={14} style={{ color: 'rgb(248, 113, 113)' }} />
                                    <span style={{ color: 'rgb(248, 113, 113)' }}>{marker}</span>
                                  </div>
                                ))}
                              </div>
                            ) : (
                              <p className="text-sm" style={{ color: 'rgb(107, 114, 128)' }}>None detected</p>
                            )}
                          </div>

                          {/* Full Content */}
                          <div className="col-span-2">
                            <h4 className="font-medium mb-2" style={{ color: 'rgb(243, 244, 246)' }}>Content</h4>
                            <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
                              {signal.original_content}
                            </p>
                          </div>
                        </div>
                      </td>
                    </tr>
                  )}
                </React.Fragment>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
