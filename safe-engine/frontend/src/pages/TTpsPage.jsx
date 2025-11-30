/**
 * TTPs Taxonomy Page
 * MITRE-style TTP Classification
 */

import { useState, useEffect } from 'react';
import { Search, Filter, ChevronDown, ChevronRight, Target, AlertTriangle } from 'lucide-react';
import apiClient from '../api/client';

const ttpCategories = {
  'TA001': { name: 'Initial Contact', color: 'rgb(59, 130, 246)' },
  'TA002': { name: 'Isolation', color: 'rgb(139, 92, 246)' },
  'TA003': { name: 'Control', color: 'rgb(239, 68, 68)' },
  'TA004': { name: 'Escalation', color: 'rgb(249, 115, 22)' },
  'TA005': { name: 'Financial Abuse', color: 'rgb(34, 197, 94)' },
  'TA006': { name: 'Technology Abuse', color: 'rgb(6, 182, 212)' },
};

export default function TTpsPage() {
  const [ttps, setTtps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [expandedCategories, setExpandedCategories] = useState({});

  useEffect(() => {
    fetchTtps();
  }, []);

  const fetchTtps = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiClient.request('/ttps');
      setTtps(data.ttps || []);
    } catch (err) {
      setError(err.message || 'Failed to fetch TTPs');
      setTtps([]);
    } finally {
      setLoading(false);
    }
  };

  const toggleCategory = (category) => {
    setExpandedCategories(prev => ({
      ...prev,
      [category]: !prev[category]
    }));
  };

  const groupedTtps = ttps.reduce((acc, ttp) => {
    const category = ttp.category || 'UNCATEGORIZED';
    if (!acc[category]) acc[category] = [];
    acc[category].push(ttp);
    return acc;
  }, {});

  const filteredCategories = Object.entries(groupedTtps).filter(([category, items]) => {
    if (!searchTerm) return true;
    const categoryMatch = category.toLowerCase().includes(searchTerm.toLowerCase());
    const itemMatch = items.some(ttp =>
      ttp.name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      ttp.description?.toLowerCase().includes(searchTerm.toLowerCase())
    );
    return categoryMatch || itemMatch;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
            TTPs Taxonomy
          </h1>
          <p style={{ color: 'rgb(156, 163, 175)' }}>
            Tactics, Techniques & Procedures for domestic violence patterns
          </p>
        </div>
        <div className="flex items-center gap-2 text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
          <Target size={16} style={{ color: 'rgb(239, 68, 68)' }} />
          <span>{ttps.length} TTPs catalogued</span>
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
          placeholder="Search TTPs by name or description..."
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
      {!loading && !error && ttps.length === 0 && (
        <div
          className="text-center py-12 rounded-lg"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <Target size={48} style={{ color: 'rgb(75, 85, 99)' }} className="mx-auto mb-4" />
          <p style={{ color: 'rgb(156, 163, 175)' }}>No TTPs catalogued yet</p>
          <p className="text-sm mt-2" style={{ color: 'rgb(107, 114, 128)' }}>
            Process signals to extract TTPs from content
          </p>
        </div>
      )}

      {/* TTP Categories */}
      {!loading && filteredCategories.length > 0 && (
        <div className="space-y-4">
          {filteredCategories.map(([category, items]) => (
            <div
              key={category}
              className="rounded-lg overflow-hidden"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            >
              {/* Category Header */}
              <button
                onClick={() => toggleCategory(category)}
                className="w-full flex items-center justify-between px-4 py-3 hover:bg-gray-700/30"
              >
                <div className="flex items-center gap-3">
                  <span
                    className="w-3 h-3 rounded-full"
                    style={{ backgroundColor: ttpCategories[category]?.color || 'rgb(75, 85, 99)' }}
                  />
                  <span className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
                    {ttpCategories[category]?.name || category}
                  </span>
                  <span
                    className="px-2 py-0.5 rounded text-xs"
                    style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(156, 163, 175)' }}
                  >
                    {items.length}
                  </span>
                </div>
                {expandedCategories[category] ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
              </button>

              {/* Category Items */}
              {expandedCategories[category] && (
                <div style={{ borderTop: '1px solid rgb(55, 65, 81)' }}>
                  {items.map((ttp, idx) => (
                    <div
                      key={ttp.id || idx}
                      className="px-4 py-3 hover:bg-gray-700/20"
                      style={{ borderBottom: idx < items.length - 1 ? '1px solid rgb(55, 65, 81)' : 'none' }}
                    >
                      <div className="flex items-start gap-3">
                        <code className="text-xs px-2 py-1 rounded" style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(96, 165, 250)' }}>
                          {ttp.ttp_id || `TTP-${idx + 1}`}
                        </code>
                        <div className="flex-1">
                          <p className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
                            {ttp.name || 'Unnamed TTP'}
                          </p>
                          <p className="text-sm mt-1" style={{ color: 'rgb(156, 163, 175)' }}>
                            {ttp.description || 'No description available'}
                          </p>
                          {ttp.lethality_indicator && (
                            <div className="flex items-center gap-1 mt-2">
                              <AlertTriangle size={12} style={{ color: 'rgb(248, 113, 113)' }} />
                              <span className="text-xs" style={{ color: 'rgb(248, 113, 113)' }}>
                                Lethality Indicator
                              </span>
                            </div>
                          )}
                        </div>
                        {ttp.signal_count > 0 && (
                          <span className="text-xs" style={{ color: 'rgb(156, 163, 175)' }}>
                            {ttp.signal_count} signals
                          </span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
