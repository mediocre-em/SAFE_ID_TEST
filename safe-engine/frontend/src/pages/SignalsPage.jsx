/**
 * Signals Master List Page
 * Connected to real API - no dummy data
 * Phase 11: Enhanced with Topic and System filters
 */

import React, { useState, useEffect } from 'react';
import { Search, Filter, Download, ChevronDown, ChevronRight, AlertTriangle, ExternalLink, Tag, Cpu, X } from 'lucide-react';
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

// Topic colors for badges
const topicColors = {
  NFS: { bg: 'rgba(239, 68, 68, 0.2)', text: 'rgb(248, 113, 113)' },
  COERCIVE_CONTROL: { bg: 'rgba(139, 92, 246, 0.2)', text: 'rgb(167, 139, 250)' },
  POST_SEP_ABUSE: { bg: 'rgba(249, 115, 22, 0.2)', text: 'rgb(251, 146, 60)' },
  TECH_MONITORING: { bg: 'rgba(6, 182, 212, 0.2)', text: 'rgb(34, 211, 238)' },
  FIN_STRANGULATION: { bg: 'rgba(34, 197, 94, 0.2)', text: 'rgb(74, 222, 128)' },
  STALKING: { bg: 'rgba(236, 72, 153, 0.2)', text: 'rgb(244, 114, 182)' },
};

export default function SignalsPage() {
  const [signals, setSignals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({
    search: '',
    silos: [],
    confidence: [],
    status: [],
    topic: '',
    system: ''
  });
  const [expandedSignal, setExpandedSignal] = useState(null);
  const [showFilters, setShowFilters] = useState(false);

  // Phase 11: Topics and Systems for filtering
  const [topics, setTopics] = useState([]);
  const [systems, setSystems] = useState([]);
  const [facets, setFacets] = useState({ topics: {}, enabling_systems: {} });

  useEffect(() => {
    fetchSignals();
    fetchTopicsAndSystems();
  }, []);

  const fetchTopicsAndSystems = async () => {
    try {
      // Fetch available topics
      const topicsResp = await apiClient.request('/api/v1/enrichment/topics');
      setTopics(topicsResp.topics || []);

      // Fetch available systems
      const systemsResp = await apiClient.request('/api/v1/enrichment/systems');
      setSystems(systemsResp.systems || []);
    } catch (err) {
      console.error('Failed to fetch topics/systems:', err);
    }
  };

  const fetchSignals = async () => {
    setLoading(true);
    setError(null);
    try {
      // Use search API to support topic/system filters
      const params = {};
      if (filters.topic) params.topic = filters.topic;
      if (filters.system) params.enabling_system = filters.system;
      if (filters.search) params.q = filters.search;

      const data = await apiClient.searchSignals(params);
      setSignals(data.results || []);
      if (data.facets) {
        setFacets(data.facets);
      }
    } catch (err) {
      // Fallback to regular signals endpoint if search fails
      try {
        const data = await apiClient.getSignals();
        setSignals(data.signals || []);
      } catch (fallbackErr) {
        setError(fallbackErr.message || 'Failed to fetch signals');
        setSignals([]);
      }
    } finally {
      setLoading(false);
    }
  };

  // Re-fetch when filters change
  useEffect(() => {
    const timeout = setTimeout(() => {
      fetchSignals();
    }, 300); // Debounce
    return () => clearTimeout(timeout);
  }, [filters.topic, filters.system]);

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

      {/* Phase 11: Topic and System Filters */}
      <div className="flex gap-4 items-center flex-wrap">
        {/* Topic Filter */}
        <div className="flex items-center gap-2">
          <Tag size={16} style={{ color: 'rgb(139, 92, 246)' }} />
          <select
            value={filters.topic}
            onChange={(e) => setFilters({ ...filters, topic: e.target.value })}
            className="px-3 py-2 rounded-lg text-sm"
            style={{
              backgroundColor: 'rgb(31, 41, 55)',
              border: '1px solid rgb(55, 65, 81)',
              color: 'rgb(243, 244, 246)',
              minWidth: '180px'
            }}
          >
            <option value="">All Topics</option>
            {topics.map(topic => (
              <option key={topic.code} value={topic.code}>
                {topic.name} {facets.topics?.[topic.code]?.count ? `(${facets.topics[topic.code].count})` : ''}
              </option>
            ))}
          </select>
        </div>

        {/* System Filter */}
        <div className="flex items-center gap-2">
          <Cpu size={16} style={{ color: 'rgb(6, 182, 212)' }} />
          <select
            value={filters.system}
            onChange={(e) => setFilters({ ...filters, system: e.target.value })}
            className="px-3 py-2 rounded-lg text-sm"
            style={{
              backgroundColor: 'rgb(31, 41, 55)',
              border: '1px solid rgb(55, 65, 81)',
              color: 'rgb(243, 244, 246)',
              minWidth: '180px'
            }}
          >
            <option value="">All Systems</option>
            {systems.map(sys => (
              <option key={sys.code} value={sys.code}>
                {sys.name} {facets.enabling_systems?.[sys.code]?.count ? `(${facets.enabling_systems[sys.code].count})` : ''}
              </option>
            ))}
          </select>
        </div>

        {/* Active Filters */}
        {(filters.topic || filters.system) && (
          <div className="flex items-center gap-2">
            {filters.topic && (
              <span
                className="px-2 py-1 rounded-full text-xs flex items-center gap-1"
                style={{
                  backgroundColor: topicColors[filters.topic]?.bg || 'rgba(139, 92, 246, 0.2)',
                  color: topicColors[filters.topic]?.text || 'rgb(167, 139, 250)'
                }}
              >
                {topics.find(t => t.code === filters.topic)?.name || filters.topic}
                <button
                  onClick={() => setFilters({ ...filters, topic: '' })}
                  className="hover:opacity-70"
                >
                  <X size={12} />
                </button>
              </span>
            )}
            {filters.system && (
              <span
                className="px-2 py-1 rounded-full text-xs flex items-center gap-1"
                style={{ backgroundColor: 'rgba(6, 182, 212, 0.2)', color: 'rgb(34, 211, 238)' }}
              >
                {systems.find(s => s.code === filters.system)?.name || filters.system}
                <button
                  onClick={() => setFilters({ ...filters, system: '' })}
                  className="hover:opacity-70"
                >
                  <X size={12} />
                </button>
              </span>
            )}
            <button
              onClick={() => setFilters({ ...filters, topic: '', system: '' })}
              className="text-xs px-2 py-1 rounded hover:bg-gray-700"
              style={{ color: 'rgb(156, 163, 175)' }}
            >
              Clear all
            </button>
          </div>
        )}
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
                <th className="text-left px-4 py-3 text-sm font-medium" style={{ color: 'rgb(156, 163, 175)' }}>Topics</th>
                <th className="text-left px-4 py-3 text-sm font-medium" style={{ color: 'rgb(156, 163, 175)' }}>Systems</th>
                <th className="text-left px-4 py-3 text-sm font-medium" style={{ color: 'rgb(156, 163, 175)' }}>Status</th>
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
                    {/* Topics column */}
                    <td className="px-4 py-3">
                      <div className="flex flex-wrap gap-1">
                        {signal.topic_codes?.length > 0 ? signal.topic_codes.map((topic) => (
                          <span
                            key={topic}
                            className="px-2 py-0.5 rounded text-xs font-medium flex items-center gap-1"
                            style={{
                              backgroundColor: topicColors[topic]?.bg || 'rgba(139, 92, 246, 0.2)',
                              color: topicColors[topic]?.text || 'rgb(167, 139, 250)'
                            }}
                          >
                            <Tag size={10} />
                            {topic}
                          </span>
                        )) : <span style={{ color: 'rgb(107, 114, 128)' }}>-</span>}
                      </div>
                    </td>
                    {/* Systems column */}
                    <td className="px-4 py-3">
                      <div className="flex flex-wrap gap-1">
                        {signal.system_codes?.length > 0 ? signal.system_codes.map((system) => (
                          <span
                            key={system}
                            className="px-2 py-0.5 rounded text-xs font-medium flex items-center gap-1"
                            style={{
                              backgroundColor: 'rgba(6, 182, 212, 0.2)',
                              color: 'rgb(34, 211, 238)'
                            }}
                          >
                            <Cpu size={10} />
                            {system}
                          </span>
                        )) : <span style={{ color: 'rgb(107, 114, 128)' }}>-</span>}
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
                      <td colSpan={8} className="px-4 py-4" style={{ backgroundColor: 'rgb(17, 24, 39)' }}>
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
