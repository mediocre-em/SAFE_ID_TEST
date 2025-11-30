/**
 * Patterns Page
 * Cross-silo pattern convergence tracking
 */

import { useState, useEffect } from 'react';
import { Search, Network, ChevronDown, ChevronRight, AlertTriangle, TrendingUp } from 'lucide-react';
import apiClient from '../api/client';

const maturityColors = {
  EMERGING: { bg: 'rgba(251, 191, 36, 0.2)', text: 'rgb(251, 191, 36)' },
  DEVELOPING: { bg: 'rgba(59, 130, 246, 0.2)', text: 'rgb(96, 165, 250)' },
  ESTABLISHED: { bg: 'rgba(34, 197, 94, 0.2)', text: 'rgb(74, 222, 128)' },
  VALIDATED: { bg: 'rgba(139, 92, 246, 0.2)', text: 'rgb(167, 139, 250)' },
};

const siloColors = {
  Q1: 'rgb(59, 130, 246)',
  Q2: 'rgb(139, 92, 246)',
  Q3: 'rgb(34, 197, 94)',
  Q4: 'rgb(239, 68, 68)',
  Q5: 'rgb(249, 115, 22)',
  Q6: 'rgb(6, 182, 212)',
};

export default function PatternsPage() {
  const [patterns, setPatterns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [expandedPattern, setExpandedPattern] = useState(null);
  const [filterMaturity, setFilterMaturity] = useState('all');

  useEffect(() => {
    fetchPatterns();
  }, []);

  const fetchPatterns = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiClient.getPatterns();
      setPatterns(data.patterns || []);
    } catch (err) {
      setError(err.message || 'Failed to fetch patterns');
      setPatterns([]);
    } finally {
      setLoading(false);
    }
  };

  const filteredPatterns = patterns.filter(pattern => {
    if (filterMaturity !== 'all' && pattern.maturity !== filterMaturity) return false;
    if (searchTerm && !pattern.pattern_type?.toLowerCase().includes(searchTerm.toLowerCase())) {
      return false;
    }
    return true;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>Patterns</h1>
          <p style={{ color: 'rgb(156, 163, 175)' }}>Cross-silo pattern convergence and maturity tracking</p>
        </div>
        <div className="flex items-center gap-2 text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
          <Network size={16} style={{ color: 'rgb(139, 92, 246)' }} />
          <span>{patterns.length} patterns detected</span>
        </div>
      </div>

      {/* Filters */}
      <div className="flex gap-4">
        {/* Search */}
        <div className="relative flex-1">
          <Search
            className="absolute left-3 top-1/2 transform -translate-y-1/2"
            size={20}
            style={{ color: 'rgb(156, 163, 175)' }}
          />
          <input
            type="text"
            placeholder="Search patterns..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-10 pr-4 py-3 rounded-lg text-sm"
            style={{
              backgroundColor: 'rgb(31, 41, 55)',
              border: '1px solid rgb(55, 65, 81)',
              color: 'rgb(243, 244, 246)'
            }}
          />
        </div>

        {/* Maturity Filter */}
        <select
          value={filterMaturity}
          onChange={(e) => setFilterMaturity(e.target.value)}
          className="px-4 py-3 rounded-lg text-sm"
          style={{
            backgroundColor: 'rgb(31, 41, 55)',
            border: '1px solid rgb(55, 65, 81)',
            color: 'rgb(243, 244, 246)'
          }}
        >
          <option value="all">All Maturity Levels</option>
          <option value="EMERGING">Emerging</option>
          <option value="DEVELOPING">Developing</option>
          <option value="ESTABLISHED">Established</option>
          <option value="VALIDATED">Validated</option>
        </select>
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
      {!loading && !error && filteredPatterns.length === 0 && (
        <div
          className="text-center py-12 rounded-lg"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <Network size={48} style={{ color: 'rgb(75, 85, 99)' }} className="mx-auto mb-4" />
          <p style={{ color: 'rgb(156, 163, 175)' }}>No patterns detected yet</p>
          <p className="text-sm mt-2" style={{ color: 'rgb(107, 114, 128)' }}>
            Patterns emerge from cross-silo signal convergence
          </p>
        </div>
      )}

      {/* Patterns Grid */}
      {!loading && filteredPatterns.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {filteredPatterns.map((pattern) => (
            <div
              key={pattern.id}
              className="rounded-lg overflow-hidden cursor-pointer hover:ring-1 hover:ring-purple-500/50"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
              onClick={() => setExpandedPattern(expandedPattern === pattern.id ? null : pattern.id)}
            >
              {/* Pattern Header */}
              <div className="p-4">
                <div className="flex items-start justify-between">
                  <div>
                    <code className="text-xs" style={{ color: 'rgb(96, 165, 250)' }}>
                      {pattern.pattern_id || pattern.id?.slice(0, 8)}
                    </code>
                    <h3 className="font-medium mt-1" style={{ color: 'rgb(243, 244, 246)' }}>
                      {pattern.pattern_type || 'Unknown Pattern'}
                    </h3>
                  </div>
                  <span
                    className="px-2 py-1 rounded text-xs"
                    style={{
                      backgroundColor: maturityColors[pattern.maturity]?.bg || 'rgba(75, 85, 99, 0.5)',
                      color: maturityColors[pattern.maturity]?.text || 'rgb(156, 163, 175)'
                    }}
                  >
                    {pattern.maturity || 'UNKNOWN'}
                  </span>
                </div>

                {/* Silo Coverage */}
                <div className="flex items-center gap-2 mt-3">
                  <span className="text-xs" style={{ color: 'rgb(156, 163, 175)' }}>Silos:</span>
                  <div className="flex gap-1">
                    {pattern.contributing_silos?.map(silo => (
                      <span
                        key={silo}
                        className="w-6 h-6 rounded flex items-center justify-center text-xs font-medium"
                        style={{ backgroundColor: siloColors[silo] || 'rgb(75, 85, 99)', color: 'white' }}
                      >
                        {silo.replace('Q', '')}
                      </span>
                    )) || <span style={{ color: 'rgb(107, 114, 128)' }}>-</span>}
                  </div>
                </div>

                {/* Stats Row */}
                <div className="flex items-center gap-4 mt-3 text-xs" style={{ color: 'rgb(156, 163, 175)' }}>
                  <span>{pattern.signal_count || 0} signals</span>
                  {pattern.contradiction_count > 0 && (
                    <span className="flex items-center gap-1" style={{ color: 'rgb(251, 191, 36)' }}>
                      <AlertTriangle size={12} />
                      {pattern.contradiction_count} contradictions
                    </span>
                  )}
                  {pattern.lethality_associated && (
                    <span className="flex items-center gap-1" style={{ color: 'rgb(248, 113, 113)' }}>
                      <AlertTriangle size={12} />
                      Lethality
                    </span>
                  )}
                </div>
              </div>

              {/* Expanded Details */}
              {expandedPattern === pattern.id && (
                <div
                  className="px-4 py-3"
                  style={{ backgroundColor: 'rgb(17, 24, 39)', borderTop: '1px solid rgb(55, 65, 81)' }}
                >
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <span style={{ color: 'rgb(156, 163, 175)' }}>Convergence Level</span>
                      <p className="mt-1" style={{ color: 'rgb(243, 244, 246)' }}>
                        {pattern.convergence_level || 'N/A'}
                      </p>
                    </div>
                    <div>
                      <span style={{ color: 'rgb(156, 163, 175)' }}>First Detected</span>
                      <p className="mt-1" style={{ color: 'rgb(243, 244, 246)' }}>
                        {pattern.first_seen ? new Date(pattern.first_seen).toLocaleDateString() : 'N/A'}
                      </p>
                    </div>
                    <div className="col-span-2">
                      <span style={{ color: 'rgb(156, 163, 175)' }}>Description</span>
                      <p className="mt-1" style={{ color: 'rgb(243, 244, 246)' }}>
                        {pattern.description || 'No description available'}
                      </p>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
