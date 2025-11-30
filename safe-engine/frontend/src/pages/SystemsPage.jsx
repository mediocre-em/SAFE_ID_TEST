/**
 * Systems Inventory Page
 * Track systems enabling harm (Q5 focus)
 */

import { useState, useEffect } from 'react';
import { Search, Building2, AlertTriangle, ExternalLink, Filter } from 'lucide-react';
import apiClient from '../api/client';

const systemTypes = {
  LEGAL: { name: 'Legal System', color: 'rgb(59, 130, 246)' },
  FINANCIAL: { name: 'Financial System', color: 'rgb(34, 197, 94)' },
  HEALTHCARE: { name: 'Healthcare', color: 'rgb(139, 92, 246)' },
  HOUSING: { name: 'Housing', color: 'rgb(249, 115, 22)' },
  CHILDCARE: { name: 'Child Services', color: 'rgb(239, 68, 68)' },
  TECHNOLOGY: { name: 'Technology', color: 'rgb(6, 182, 212)' },
  IMMIGRATION: { name: 'Immigration', color: 'rgb(251, 191, 36)' },
  OTHER: { name: 'Other', color: 'rgb(156, 163, 175)' },
};

export default function SystemsPage() {
  const [systems, setSystems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState('all');

  useEffect(() => {
    fetchSystems();
  }, []);

  const fetchSystems = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiClient.request('/systems');
      setSystems(data.systems || []);
    } catch (err) {
      setError(err.message || 'Failed to fetch systems');
      setSystems([]);
    } finally {
      setLoading(false);
    }
  };

  const filteredSystems = systems.filter(system => {
    if (filterType !== 'all' && system.system_type !== filterType) return false;
    if (searchTerm && !system.name?.toLowerCase().includes(searchTerm.toLowerCase())) {
      return false;
    }
    return true;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>Systems Inventory</h1>
          <p style={{ color: 'rgb(156, 163, 175)' }}>
            Institutional systems identified in harm patterns (Q5)
          </p>
        </div>
        <div className="flex items-center gap-2 text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
          <Building2 size={16} style={{ color: 'rgb(249, 115, 22)' }} />
          <span>{systems.length} systems tracked</span>
        </div>
      </div>

      {/* Filters */}
      <div className="flex gap-4">
        <div className="relative flex-1">
          <Search
            className="absolute left-3 top-1/2 transform -translate-y-1/2"
            size={20}
            style={{ color: 'rgb(156, 163, 175)' }}
          />
          <input
            type="text"
            placeholder="Search systems..."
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
        <select
          value={filterType}
          onChange={(e) => setFilterType(e.target.value)}
          className="px-4 py-3 rounded-lg text-sm"
          style={{
            backgroundColor: 'rgb(31, 41, 55)',
            border: '1px solid rgb(55, 65, 81)',
            color: 'rgb(243, 244, 246)'
          }}
        >
          <option value="all">All System Types</option>
          {Object.entries(systemTypes).map(([key, { name }]) => (
            <option key={key} value={key}>{name}</option>
          ))}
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
          <div className="animate-spin w-8 h-8 border-2 border-t-transparent rounded-full" style={{ borderColor: 'rgb(249, 115, 22)', borderTopColor: 'transparent' }} />
        </div>
      )}

      {/* Empty State */}
      {!loading && !error && filteredSystems.length === 0 && (
        <div
          className="text-center py-12 rounded-lg"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <Building2 size={48} style={{ color: 'rgb(75, 85, 99)' }} className="mx-auto mb-4" />
          <p style={{ color: 'rgb(156, 163, 175)' }}>No systems tracked yet</p>
          <p className="text-sm mt-2" style={{ color: 'rgb(107, 114, 128)' }}>
            Systems are identified from Q5 silo analysis
          </p>
        </div>
      )}

      {/* Systems Grid */}
      {!loading && filteredSystems.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredSystems.map((system) => (
            <div
              key={system.id}
              className="rounded-lg p-4"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-2">
                  <span
                    className="w-2 h-2 rounded-full"
                    style={{ backgroundColor: systemTypes[system.system_type]?.color || 'rgb(156, 163, 175)' }}
                  />
                  <span className="text-xs" style={{ color: 'rgb(156, 163, 175)' }}>
                    {systemTypes[system.system_type]?.name || system.system_type}
                  </span>
                </div>
                {system.enablement_severity === 'HIGH' && (
                  <AlertTriangle size={16} style={{ color: 'rgb(248, 113, 113)' }} />
                )}
              </div>

              <h3 className="font-medium mt-2" style={{ color: 'rgb(243, 244, 246)' }}>
                {system.name || 'Unknown System'}
              </h3>

              <p className="text-sm mt-2 line-clamp-2" style={{ color: 'rgb(156, 163, 175)' }}>
                {system.description || 'No description available'}
              </p>

              <div className="flex items-center justify-between mt-4 pt-3" style={{ borderTop: '1px solid rgb(55, 65, 81)' }}>
                <span className="text-xs" style={{ color: 'rgb(156, 163, 175)' }}>
                  {system.pattern_count || 0} patterns linked
                </span>
                {system.external_link && (
                  <a
                    href={system.external_link}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-1 text-xs hover:underline"
                    style={{ color: 'rgb(96, 165, 250)' }}
                    onClick={(e) => e.stopPropagation()}
                  >
                    <ExternalLink size={12} />
                    Details
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
