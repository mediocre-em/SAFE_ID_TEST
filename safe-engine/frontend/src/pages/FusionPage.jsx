/**
 * Fusion / Convergence Center Page
 * Cross-silo intelligence fusion and convergence analysis
 */

import { useState, useEffect } from 'react';
import { Layers, AlertTriangle, TrendingUp, RefreshCw } from 'lucide-react';
import apiClient from '../api/client';

const siloColors = {
  Q1: 'rgb(59, 130, 246)',
  Q2: 'rgb(139, 92, 246)',
  Q3: 'rgb(34, 197, 94)',
  Q4: 'rgb(239, 68, 68)',
  Q5: 'rgb(249, 115, 22)',
  Q6: 'rgb(6, 182, 212)',
};

const convergenceLevels = {
  NONE: { label: 'No Convergence', color: 'rgb(107, 114, 128)' },
  WEAK: { label: 'Weak', color: 'rgb(251, 191, 36)' },
  MODERATE: { label: 'Moderate', color: 'rgb(59, 130, 246)' },
  STRONG: { label: 'Strong', color: 'rgb(34, 197, 94)' },
  CRITICAL: { label: 'Critical', color: 'rgb(239, 68, 68)' },
};

export default function FusionPage() {
  const [fusionData, setFusionData] = useState(null);
  const [patterns, setPatterns] = useState([]);
  const [contradictions, setContradictions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchFusionData();
  }, []);

  const fetchFusionData = async () => {
    setLoading(true);
    setError(null);
    try {
      // Fetch multiple data sources
      const [patternsRes, statsRes] = await Promise.all([
        apiClient.getPatterns().catch(() => ({ patterns: [] })),
        apiClient.getStats().catch(() => ({})),
      ]);

      setPatterns(patternsRes.patterns || []);

      // Calculate fusion summary from patterns
      const siloCount = new Set(
        (patternsRes.patterns || []).flatMap(p => p.contributing_silos || [])
      ).size;

      setFusionData({
        total_patterns: patternsRes.patterns?.length || 0,
        total_signals: statsRes.signals || 0,
        silo_coverage: siloCount,
        convergence_events: (patternsRes.patterns || []).filter(p =>
          (p.contributing_silos?.length || 0) >= 3
        ).length,
      });

      // Extract contradictions from patterns
      const allContradictions = (patternsRes.patterns || [])
        .filter(p => p.contradictions?.length > 0)
        .flatMap(p => p.contradictions.map(c => ({
          ...c,
          pattern_id: p.pattern_id,
          pattern_type: p.pattern_type,
        })));
      setContradictions(allContradictions);

    } catch (err) {
      setError(err.message || 'Failed to fetch fusion data');
    } finally {
      setLoading(false);
    }
  };

  // Group patterns by convergence level
  const convergingPatterns = patterns
    .filter(p => (p.contributing_silos?.length || 0) >= 2)
    .sort((a, b) => (b.contributing_silos?.length || 0) - (a.contributing_silos?.length || 0));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
            Convergence Center
          </h1>
          <p style={{ color: 'rgb(156, 163, 175)' }}>
            Cross-silo intelligence fusion and pattern convergence
          </p>
        </div>
        <button
          onClick={fetchFusionData}
          disabled={loading}
          className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm"
          style={{ backgroundColor: 'rgb(139, 92, 246)', color: 'white' }}
        >
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
          Refresh
        </button>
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

      {!loading && (
        <>
          {/* Stats Cards */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div
              className="rounded-lg p-4"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            >
              <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Total Signals</p>
              <p className="text-3xl font-bold mt-1" style={{ color: 'rgb(96, 165, 250)' }}>
                {fusionData?.total_signals || 0}
              </p>
            </div>
            <div
              className="rounded-lg p-4"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            >
              <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Patterns Detected</p>
              <p className="text-3xl font-bold mt-1" style={{ color: 'rgb(139, 92, 246)' }}>
                {fusionData?.total_patterns || 0}
              </p>
            </div>
            <div
              className="rounded-lg p-4"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            >
              <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Silo Coverage</p>
              <p className="text-3xl font-bold mt-1" style={{ color: 'rgb(74, 222, 128)' }}>
                {fusionData?.silo_coverage || 0}/6
              </p>
            </div>
            <div
              className="rounded-lg p-4"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            >
              <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Convergence Events</p>
              <p className="text-3xl font-bold mt-1" style={{ color: 'rgb(251, 191, 36)' }}>
                {fusionData?.convergence_events || 0}
              </p>
            </div>
          </div>

          {/* Silo Coverage Visualization */}
          <div
            className="rounded-lg p-6"
            style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
          >
            <h2 className="text-lg font-semibold mb-4" style={{ color: 'rgb(243, 244, 246)' }}>
              Silo Coverage
            </h2>
            <div className="grid grid-cols-6 gap-4">
              {Object.entries(siloColors).map(([silo, color]) => {
                const siloPatterns = patterns.filter(p =>
                  p.contributing_silos?.includes(silo)
                ).length;
                return (
                  <div key={silo} className="text-center">
                    <div
                      className="w-16 h-16 rounded-lg mx-auto flex items-center justify-center text-2xl font-bold"
                      style={{
                        backgroundColor: siloPatterns > 0 ? color : 'rgb(55, 65, 81)',
                        color: 'white',
                        opacity: siloPatterns > 0 ? 1 : 0.4
                      }}
                    >
                      {silo.replace('Q', '')}
                    </div>
                    <p className="text-xs mt-2" style={{ color: 'rgb(156, 163, 175)' }}>
                      {siloPatterns} patterns
                    </p>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Converging Patterns */}
          <div
            className="rounded-lg p-6"
            style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
          >
            <h2 className="text-lg font-semibold mb-4" style={{ color: 'rgb(243, 244, 246)' }}>
              Converging Patterns
            </h2>

            {convergingPatterns.length === 0 ? (
              <div className="text-center py-8">
                <Layers size={48} style={{ color: 'rgb(75, 85, 99)' }} className="mx-auto mb-4" />
                <p style={{ color: 'rgb(156, 163, 175)' }}>No cross-silo convergence detected yet</p>
                <p className="text-sm mt-2" style={{ color: 'rgb(107, 114, 128)' }}>
                  Patterns converge when detected across multiple silos
                </p>
              </div>
            ) : (
              <div className="space-y-3">
                {convergingPatterns.map((pattern) => (
                  <div
                    key={pattern.id}
                    className="p-4 rounded-lg"
                    style={{ backgroundColor: 'rgb(17, 24, 39)', border: '1px solid rgb(55, 65, 81)' }}
                  >
                    <div className="flex items-start justify-between">
                      <div>
                        <code className="text-xs" style={{ color: 'rgb(96, 165, 250)' }}>
                          {pattern.pattern_id || pattern.id?.slice(0, 8)}
                        </code>
                        <h3 className="font-medium mt-1" style={{ color: 'rgb(243, 244, 246)' }}>
                          {pattern.pattern_type || 'Unknown Pattern'}
                        </h3>
                      </div>
                      <div className="flex gap-1">
                        {pattern.contributing_silos?.map(silo => (
                          <span
                            key={silo}
                            className="w-6 h-6 rounded flex items-center justify-center text-xs font-medium"
                            style={{ backgroundColor: siloColors[silo] || 'rgb(75, 85, 99)', color: 'white' }}
                          >
                            {silo.replace('Q', '')}
                          </span>
                        ))}
                      </div>
                    </div>
                    <div className="flex items-center gap-4 mt-3 text-xs" style={{ color: 'rgb(156, 163, 175)' }}>
                      <span>{pattern.signal_count || 0} signals</span>
                      <span>{pattern.contributing_silos?.length || 0} silos</span>
                      {pattern.lethality_associated && (
                        <span className="flex items-center gap-1" style={{ color: 'rgb(248, 113, 113)' }}>
                          <AlertTriangle size={12} />
                          Lethality
                        </span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Contradictions Panel */}
          {contradictions.length > 0 && (
            <div
              className="rounded-lg p-6"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgba(251, 191, 36, 0.3)' }}
            >
              <h2 className="text-lg font-semibold mb-4 flex items-center gap-2" style={{ color: 'rgb(251, 191, 36)' }}>
                <AlertTriangle size={20} />
                Cross-Silo Contradictions
              </h2>
              <p className="text-sm mb-4" style={{ color: 'rgb(156, 163, 175)' }}>
                Article 8: Contradictions are preserved, not resolved
              </p>
              <div className="space-y-3">
                {contradictions.slice(0, 5).map((contradiction, idx) => (
                  <div
                    key={idx}
                    className="p-3 rounded-lg"
                    style={{ backgroundColor: 'rgb(17, 24, 39)' }}
                  >
                    <div className="flex items-center gap-2 text-xs mb-2" style={{ color: 'rgb(156, 163, 175)' }}>
                      <span
                        className="px-2 py-0.5 rounded"
                        style={{ backgroundColor: siloColors[contradiction.silo_a] || 'rgb(75, 85, 99)', color: 'white' }}
                      >
                        {contradiction.silo_a}
                      </span>
                      <span>vs</span>
                      <span
                        className="px-2 py-0.5 rounded"
                        style={{ backgroundColor: siloColors[contradiction.silo_b] || 'rgb(75, 85, 99)', color: 'white' }}
                      >
                        {contradiction.silo_b}
                      </span>
                    </div>
                    <p className="text-sm" style={{ color: 'rgb(243, 244, 246)' }}>
                      {contradiction.description || 'Conflicting evidence detected'}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
