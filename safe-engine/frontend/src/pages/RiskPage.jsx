/**
 * Risk Geometry Dashboard
 * Module 7: Non-predictive risk configuration detection
 */

import { useState, useEffect } from 'react';
import { AlertTriangle, Shield, Activity, RefreshCw, Info } from 'lucide-react';
import apiClient from '../api/client';

const riskCategories = {
  LETHALITY_PRESENT: { label: 'Lethality Present', color: 'rgb(239, 68, 68)', description: 'Known lethality markers detected' },
  COERCIVE_CONTROL: { label: 'Coercive Control', color: 'rgb(249, 115, 22)', description: 'Pattern of controlling behavior' },
  ESCALATING: { label: 'Escalating', color: 'rgb(251, 191, 36)', description: 'Pattern of increasing severity' },
  MULTI_DOMAIN: { label: 'Multi-Domain', color: 'rgb(139, 92, 246)', description: 'Harm across multiple life areas' },
  SYSTEM_INVOLVED: { label: 'System Involved', color: 'rgb(59, 130, 246)', description: 'Institutional systems implicated' },
};

const lethalityMarkers = [
  { id: 'STRANGULATION', name: 'Strangulation/Choking', description: 'Prior strangulation 7x increases homicide risk' },
  { id: 'WEAPONS_ACCESS', name: 'Weapons Access', description: 'Access to firearms or weapons' },
  { id: 'THREATS_TO_KILL', name: 'Threats to Kill', description: 'Direct threats to victim\'s life' },
  { id: 'SEPARATION_RISK', name: 'Separation Risk', description: 'Recent or planned separation' },
  { id: 'PREGNANCY', name: 'Pregnancy', description: 'Victim is pregnant or recently gave birth' },
  { id: 'PRIOR_VIOLENCE', name: 'Prior Violence', description: 'History of physical violence' },
  { id: 'CHILD_INVOLVED', name: 'Children Involved', description: 'Children present or custody disputes' },
  { id: 'SURVEILLANCE', name: 'Surveillance/Stalking', description: 'Pattern of monitoring or stalking' },
];

export default function RiskPage() {
  const [signals, setSignals] = useState([]);
  const [riskConfigurations, setRiskConfigurations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [markerCounts, setMarkerCounts] = useState({});

  useEffect(() => {
    fetchRiskData();
  }, []);

  const fetchRiskData = async () => {
    setLoading(true);
    setError(null);
    try {
      // Fetch signals with lethality markers
      const signalsData = await apiClient.getSignals(100);
      const signalsWithLethality = (signalsData.signals || []).filter(
        s => s.lethality_markers?.length > 0
      );
      setSignals(signalsWithLethality);

      // Count marker occurrences
      const counts = {};
      signalsWithLethality.forEach(signal => {
        (signal.lethality_markers || []).forEach(marker => {
          counts[marker] = (counts[marker] || 0) + 1;
        });
      });
      setMarkerCounts(counts);

      // Try to fetch risk configurations from API
      try {
        const riskData = await apiClient.request('/api/v1/risk/configurations');
        setRiskConfigurations(riskData.configurations || []);
      } catch (e) {
        // Risk API may not exist, use signal-derived data
        setRiskConfigurations([]);
      }

    } catch (err) {
      setError(err.message || 'Failed to fetch risk data');
    } finally {
      setLoading(false);
    }
  };

  const totalLethalitySignals = signals.length;
  const uniqueMarkersDetected = Object.keys(markerCounts).length;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
            Risk Geometry
          </h1>
          <p style={{ color: 'rgb(156, 163, 175)' }}>
            Non-predictive risk configuration detection (Module 7)
          </p>
        </div>
        <button
          onClick={fetchRiskData}
          disabled={loading}
          className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm"
          style={{ backgroundColor: 'rgb(239, 68, 68)', color: 'white' }}
        >
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
          Refresh
        </button>
      </div>

      {/* Constitutional Notice */}
      <div
        className="flex items-start gap-3 p-4 rounded-lg"
        style={{ backgroundColor: 'rgba(139, 92, 246, 0.1)', border: '1px solid rgba(139, 92, 246, 0.3)' }}
      >
        <Info size={20} style={{ color: 'rgb(139, 92, 246)' }} className="flex-shrink-0 mt-0.5" />
        <div>
          <p className="font-medium" style={{ color: 'rgb(167, 139, 250)' }}>Constitutional Compliance</p>
          <p className="text-sm mt-1" style={{ color: 'rgb(156, 163, 175)' }}>
            Module 6: Pattern-level only, NEVER person_id | Article 10: Survivor safety override | Article 13: Categories NOT scores
          </p>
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
          <div className="animate-spin w-8 h-8 border-2 border-t-transparent rounded-full" style={{ borderColor: 'rgb(239, 68, 68)', borderTopColor: 'transparent' }} />
        </div>
      )}

      {!loading && (
        <>
          {/* Stats Overview */}
          <div className="grid grid-cols-3 gap-4">
            <div
              className="rounded-lg p-4"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            >
              <div className="flex items-center gap-2">
                <AlertTriangle size={20} style={{ color: 'rgb(239, 68, 68)' }} />
                <span className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Lethality Signals</span>
              </div>
              <p className="text-3xl font-bold mt-2" style={{ color: 'rgb(248, 113, 113)' }}>
                {totalLethalitySignals}
              </p>
            </div>
            <div
              className="rounded-lg p-4"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            >
              <div className="flex items-center gap-2">
                <Shield size={20} style={{ color: 'rgb(249, 115, 22)' }} />
                <span className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Unique Markers</span>
              </div>
              <p className="text-3xl font-bold mt-2" style={{ color: 'rgb(249, 115, 22)' }}>
                {uniqueMarkersDetected}
              </p>
            </div>
            <div
              className="rounded-lg p-4"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
            >
              <div className="flex items-center gap-2">
                <Activity size={20} style={{ color: 'rgb(251, 191, 36)' }} />
                <span className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Configurations</span>
              </div>
              <p className="text-3xl font-bold mt-2" style={{ color: 'rgb(251, 191, 36)' }}>
                {riskConfigurations.length}
              </p>
            </div>
          </div>

          {/* Lethality Markers Grid */}
          <div
            className="rounded-lg p-6"
            style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
          >
            <h2 className="text-lg font-semibold mb-4 flex items-center gap-2" style={{ color: 'rgb(243, 244, 246)' }}>
              <AlertTriangle size={20} style={{ color: 'rgb(239, 68, 68)' }} />
              Lethality Markers Detected
            </h2>

            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              {lethalityMarkers.map((marker) => {
                const count = markerCounts[marker.id] || 0;
                const isDetected = count > 0;

                return (
                  <div
                    key={marker.id}
                    className="p-4 rounded-lg"
                    style={{
                      backgroundColor: isDetected ? 'rgba(239, 68, 68, 0.1)' : 'rgb(17, 24, 39)',
                      border: isDetected ? '1px solid rgba(239, 68, 68, 0.3)' : '1px solid rgb(55, 65, 81)'
                    }}
                  >
                    <div className="flex items-center justify-between">
                      <span
                        className="font-medium text-sm"
                        style={{ color: isDetected ? 'rgb(248, 113, 113)' : 'rgb(156, 163, 175)' }}
                      >
                        {marker.name}
                      </span>
                      {isDetected && (
                        <span
                          className="px-2 py-0.5 rounded text-xs font-bold"
                          style={{ backgroundColor: 'rgb(239, 68, 68)', color: 'white' }}
                        >
                          {count}
                        </span>
                      )}
                    </div>
                    <p className="text-xs mt-2" style={{ color: 'rgb(107, 114, 128)' }}>
                      {marker.description}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Risk Categories */}
          <div
            className="rounded-lg p-6"
            style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
          >
            <h2 className="text-lg font-semibold mb-4" style={{ color: 'rgb(243, 244, 246)' }}>
              Risk Categories (Non-Predictive)
            </h2>
            <p className="text-sm mb-4" style={{ color: 'rgb(156, 163, 175)' }}>
              Article 13: Categories describe configurations, not predict outcomes
            </p>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {Object.entries(riskCategories).map(([key, category]) => (
                <div
                  key={key}
                  className="p-4 rounded-lg flex items-start gap-3"
                  style={{ backgroundColor: 'rgb(17, 24, 39)', border: '1px solid rgb(55, 65, 81)' }}
                >
                  <span
                    className="w-3 h-3 rounded-full mt-1"
                    style={{ backgroundColor: category.color }}
                  />
                  <div>
                    <p className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
                      {category.label}
                    </p>
                    <p className="text-sm mt-1" style={{ color: 'rgb(156, 163, 175)' }}>
                      {category.description}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Recent Lethality Signals */}
          {signals.length > 0 && (
            <div
              className="rounded-lg p-6"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgba(239, 68, 68, 0.3)' }}
            >
              <h2 className="text-lg font-semibold mb-4 flex items-center gap-2" style={{ color: 'rgb(248, 113, 113)' }}>
                <AlertTriangle size={20} />
                Recent Lethality Signals
              </h2>

              <div className="space-y-3">
                {signals.slice(0, 5).map((signal) => (
                  <div
                    key={signal.id}
                    className="p-4 rounded-lg"
                    style={{ backgroundColor: 'rgb(17, 24, 39)' }}
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <code className="text-xs" style={{ color: 'rgb(248, 113, 113)' }}>
                          {signal.external_id || signal.id?.slice(0, 8)}
                        </code>
                        <p className="mt-1 text-sm" style={{ color: 'rgb(243, 244, 246)' }}>
                          {signal.original_content?.slice(0, 150)}...
                        </p>
                      </div>
                    </div>
                    <div className="flex flex-wrap gap-2 mt-3">
                      {signal.lethality_markers?.map((marker) => (
                        <span
                          key={marker}
                          className="px-2 py-1 rounded text-xs"
                          style={{ backgroundColor: 'rgba(239, 68, 68, 0.2)', color: 'rgb(248, 113, 113)' }}
                        >
                          {marker}
                        </span>
                      ))}
                    </div>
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
