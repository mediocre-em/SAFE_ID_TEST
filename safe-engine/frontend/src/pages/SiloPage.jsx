/**
 * Dynamic Silo Page
 * Displays signals filtered by silo (Q1-Q6)
 */

import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { Search, Filter, ChevronDown, ChevronRight, AlertTriangle, FileText } from 'lucide-react';
import apiClient from '../api/client';

const siloInfo = {
  q1: {
    name: 'Q1: Rigorous Evidence',
    description: 'Peer-reviewed research, systematic reviews, clinical studies',
    color: 'rgb(59, 130, 246)',
    icon: '1',
    sourceTypes: ['Academic Journals', 'Research Studies', 'Clinical Data', 'Meta-analyses']
  },
  q2: {
    name: 'Q2: Public Discourse',
    description: 'News, policy documents, public statements, media coverage',
    color: 'rgb(139, 92, 246)',
    icon: '2',
    sourceTypes: ['News Articles', 'Policy Documents', 'Public Statements', 'Media Reports']
  },
  q3: {
    name: 'Q3: Lived Experience',
    description: 'Survivor testimony, support group insights, direct accounts',
    color: 'rgb(34, 197, 94)',
    icon: '3',
    sourceTypes: ['Survivor Testimony', 'Support Group Data', 'Direct Accounts', 'Case Notes']
  },
  q4: {
    name: 'Q4: Perpetrator Tactics',
    description: 'Documented tactics, behavioral patterns, grooming strategies',
    color: 'rgb(239, 68, 68)',
    icon: '4',
    sourceTypes: ['Behavioral Analysis', 'Tactics Documentation', 'Pattern Recognition', 'Risk Indicators']
  },
  q5: {
    name: 'Q5: System Enablement',
    description: 'Institutional failures, policy gaps, systemic issues',
    color: 'rgb(249, 115, 22)',
    icon: '5',
    sourceTypes: ['System Analysis', 'Policy Gaps', 'Institutional Reviews', 'Failure Points']
  },
  q6: {
    name: 'Q6: Prevention',
    description: 'Intervention strategies, prevention programs, protective factors',
    color: 'rgb(6, 182, 212)',
    icon: '6',
    sourceTypes: ['Prevention Programs', 'Intervention Strategies', 'Protective Factors', 'Best Practices']
  },
};

export default function SiloPage() {
  const { siloId } = useParams();
  const silo = siloInfo[siloId?.toLowerCase()] || null;
  const [signals, setSignals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [expandedSignal, setExpandedSignal] = useState(null);

  useEffect(() => {
    if (siloId) {
      fetchSiloSignals();
    }
  }, [siloId]);

  const fetchSiloSignals = async () => {
    setLoading(true);
    setError(null);
    try {
      const siloCode = siloId.toUpperCase();
      const data = await apiClient.request(`/signals?silo=${siloCode}`);
      setSignals(data.signals || []);
    } catch (err) {
      setError(err.message || 'Failed to fetch signals');
      setSignals([]);
    } finally {
      setLoading(false);
    }
  };

  const filteredSignals = signals.filter(signal => {
    if (!searchTerm) return true;
    return signal.original_content?.toLowerCase().includes(searchTerm.toLowerCase()) ||
           signal.external_id?.toLowerCase().includes(searchTerm.toLowerCase());
  });

  if (!silo) {
    return (
      <div className="text-center py-12">
        <p style={{ color: 'rgb(248, 113, 113)' }}>Invalid silo: {siloId}</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Silo Header */}
      <div
        className="rounded-lg p-6"
        style={{
          backgroundColor: 'rgb(31, 41, 55)',
          border: '1px solid rgb(55, 65, 81)',
          borderLeft: `4px solid ${silo.color}`
        }}
      >
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-3">
              <span
                className="w-10 h-10 rounded-lg flex items-center justify-center text-xl font-bold"
                style={{ backgroundColor: silo.color, color: 'white' }}
              >
                {silo.icon}
              </span>
              <div>
                <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
                  {silo.name}
                </h1>
                <p style={{ color: 'rgb(156, 163, 175)' }}>{silo.description}</p>
              </div>
            </div>

            {/* Source Types */}
            <div className="flex flex-wrap gap-2 mt-4">
              {silo.sourceTypes.map((type) => (
                <span
                  key={type}
                  className="px-3 py-1 rounded-full text-xs"
                  style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(156, 163, 175)' }}
                >
                  {type}
                </span>
              ))}
            </div>
          </div>

          <div className="text-right">
            <span className="text-3xl font-bold" style={{ color: silo.color }}>
              {signals.length}
            </span>
            <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>signals</p>
          </div>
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
          placeholder={`Search ${silo.name} signals...`}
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
          <div className="animate-spin w-8 h-8 border-2 border-t-transparent rounded-full" style={{ borderColor: silo.color, borderTopColor: 'transparent' }} />
        </div>
      )}

      {/* Empty State */}
      {!loading && !error && filteredSignals.length === 0 && (
        <div
          className="text-center py-12 rounded-lg"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <FileText size={48} style={{ color: 'rgb(75, 85, 99)' }} className="mx-auto mb-4" />
          <p style={{ color: 'rgb(156, 163, 175)' }}>No signals in this silo yet</p>
          <p className="text-sm mt-2" style={{ color: 'rgb(107, 114, 128)' }}>
            Upload data that matches {silo.name} criteria
          </p>
        </div>
      )}

      {/* Signals List */}
      {!loading && filteredSignals.length > 0 && (
        <div className="space-y-3">
          {filteredSignals.map((signal) => (
            <div
              key={signal.id}
              className="rounded-lg overflow-hidden cursor-pointer"
              style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
              onClick={() => setExpandedSignal(expandedSignal === signal.id ? null : signal.id)}
            >
              <div className="p-4">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <code className="text-xs" style={{ color: silo.color }}>
                      {signal.external_id || signal.id?.slice(0, 8)}
                    </code>
                    <p className="mt-1 text-sm" style={{ color: 'rgb(243, 244, 246)' }}>
                      {signal.original_content?.slice(0, 200)}...
                    </p>
                  </div>
                  <div className="flex items-center gap-2 ml-4">
                    {signal.lethality_markers?.length > 0 && (
                      <AlertTriangle size={16} style={{ color: 'rgb(248, 113, 113)' }} />
                    )}
                    {expandedSignal === signal.id ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
                  </div>
                </div>

                <div className="flex items-center gap-4 mt-3 text-xs" style={{ color: 'rgb(156, 163, 175)' }}>
                  <span>{signal.source_channel || 'Unknown source'}</span>
                  <span>{signal.ingested_at ? new Date(signal.ingested_at).toLocaleDateString() : '-'}</span>
                  {signal.confidence && (
                    <span style={{
                      color: signal.confidence === 'HIGH' ? 'rgb(74, 222, 128)' :
                             signal.confidence === 'MEDIUM' ? 'rgb(251, 191, 36)' : 'rgb(156, 163, 175)'
                    }}>
                      {signal.confidence} confidence
                    </span>
                  )}
                </div>
              </div>

              {/* Expanded Details */}
              {expandedSignal === signal.id && (
                <div
                  className="px-4 py-4"
                  style={{ backgroundColor: 'rgb(17, 24, 39)', borderTop: '1px solid rgb(55, 65, 81)' }}
                >
                  <div className="grid grid-cols-2 gap-6">
                    <div>
                      <h4 className="font-medium mb-2" style={{ color: silo.color }}>Source Details</h4>
                      <div className="space-y-2 text-sm">
                        <div className="flex justify-between">
                          <span style={{ color: 'rgb(156, 163, 175)' }}>Channel</span>
                          <span style={{ color: 'rgb(243, 244, 246)' }}>{signal.source_channel || 'Unknown'}</span>
                        </div>
                        <div className="flex justify-between">
                          <span style={{ color: 'rgb(156, 163, 175)' }}>Trust</span>
                          <span style={{ color: signal.trust_verified ? 'rgb(74, 222, 128)' : 'rgb(251, 191, 36)' }}>
                            {signal.trust_verified ? 'Verified' : 'Unverified'}
                          </span>
                        </div>
                      </div>
                    </div>

                    {signal.lethality_markers?.length > 0 && (
                      <div>
                        <h4 className="font-medium mb-2" style={{ color: 'rgb(239, 68, 68)' }}>Lethality Markers</h4>
                        <div className="space-y-1">
                          {signal.lethality_markers.map((marker, idx) => (
                            <div key={idx} className="flex items-center gap-2 text-sm">
                              <AlertTriangle size={14} style={{ color: 'rgb(248, 113, 113)' }} />
                              <span style={{ color: 'rgb(248, 113, 113)' }}>{marker}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    <div className="col-span-2">
                      <h4 className="font-medium mb-2" style={{ color: 'rgb(243, 244, 246)' }}>Full Content</h4>
                      <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
                        {signal.original_content}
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
