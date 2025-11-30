/**
 * Signal Detail Page
 * Shows signal details, silo classifications, TTPs, and patterns
 */

import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  Signal, FileText, AlertTriangle, Tag, Shield, Activity,
  ChevronRight, Clock, CheckCircle, BookOpen, History, Link2
} from 'lucide-react';
import apiClient from '../api/client';

const siloConfig = {
  Q1: { label: 'Rigorous Evidence', color: 'rgb(59, 130, 246)', icon: BookOpen },
  Q2: { label: 'Public Discourse', color: 'rgb(139, 92, 246)', icon: Activity },
  Q3: { label: 'Lived Experience', color: 'rgb(34, 197, 94)', icon: Signal },
  Q4: { label: 'Perpetrator Tactics', color: 'rgb(239, 68, 68)', icon: AlertTriangle },
  Q5: { label: 'System Enablement', color: 'rgb(249, 115, 22)', icon: Shield },
  Q6: { label: 'Prevention', color: 'rgb(6, 182, 212)', icon: CheckCircle },
};

const harmDomainColors = {
  physical: 'rgb(239, 68, 68)',
  psychological: 'rgb(139, 92, 246)',
  financial: 'rgb(234, 179, 8)',
  sexual: 'rgb(236, 72, 153)',
  social: 'rgb(59, 130, 246)',
  technological: 'rgb(6, 182, 212)',
  legal: 'rgb(249, 115, 22)',
};

export default function SignalDetailPage() {
  const { signalId } = useParams();
  const [signal, setSignal] = useState(null);
  const [classifications, setClassifications] = useState(null);
  const [provenance, setProvenance] = useState(null);
  const [ttpProvenance, setTtpProvenance] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        setError(null);

        // Fetch signal details
        const signalData = await apiClient.getSignal(signalId);
        setSignal(signalData);

        // Fetch classifications
        try {
          const classData = await apiClient.getSignalClassifications(signalId);
          setClassifications(classData);
        } catch (e) {
          // Classifications may not exist yet
          console.log('No classifications available');
        }

        // Fetch provenance
        try {
          const provData = await apiClient.getSignalProvenance(signalId);
          setProvenance(provData.provenance);
        } catch (e) {
          console.log('No provenance available');
        }

        // Fetch TTP provenance
        try {
          const ttpProvData = await apiClient.getTTPProvenance(signalId);
          setTtpProvenance(ttpProvData.ttp_provenance || []);
        } catch (e) {
          console.log('No TTP provenance available');
        }

      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [signalId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2" style={{ borderColor: 'rgb(139, 92, 246)' }} />
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6 rounded-lg text-center" style={{ backgroundColor: 'rgb(31, 41, 55)' }}>
        <AlertTriangle size={48} className="mx-auto mb-4" style={{ color: 'rgb(239, 68, 68)' }} />
        <p style={{ color: 'rgb(243, 244, 246)' }}>Failed to load signal: {error}</p>
      </div>
    );
  }

  const participatingSilos = classifications?.participating_silos || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Signal size={32} style={{ color: 'rgb(139, 92, 246)' }} />
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
            Signal {signalId}
          </h1>
          <div className="flex items-center gap-2 mt-1">
            <span
              className="text-xs px-2 py-0.5 rounded"
              style={{
                backgroundColor: signal?.status === 'operational' ? 'rgb(34, 197, 94)' : 'rgb(234, 179, 8)',
                color: 'white'
              }}
            >
              {signal?.status || 'unknown'}
            </span>
            {signal?.source_channel && (
              <span className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
                via {signal.source_channel}
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Signal Content */}
      <div
        className="rounded-lg p-6"
        style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
      >
        <h2 className="text-lg font-semibold mb-4" style={{ color: 'rgb(243, 244, 246)' }}>
          Content
        </h2>
        <div className="prose prose-invert max-w-none">
          <p style={{ color: 'rgb(209, 213, 219)', whiteSpace: 'pre-wrap' }}>
            {signal?.original_content || signal?.content || 'No content available'}
          </p>
        </div>

        {/* Metadata */}
        <div className="mt-6 pt-6 grid grid-cols-2 md:grid-cols-4 gap-4" style={{ borderTop: '1px solid rgb(55, 65, 81)' }}>
          <div>
            <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Ingested</p>
            <p className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
              {signal?.ingested_at ? new Date(signal.ingested_at).toLocaleString() : 'N/A'}
            </p>
          </div>
          {signal?.doc_id && (
            <div>
              <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>Source Document</p>
              <Link
                to={`/documents/${signal.doc_id}`}
                className="font-medium flex items-center gap-1 hover:underline"
                style={{ color: 'rgb(96, 165, 250)' }}
              >
                <FileText size={14} />
                Document #{signal.doc_id}
              </Link>
            </div>
          )}
        </div>
      </div>

      {/* Harm Domains */}
      {signal?.harm_domains?.length > 0 && (
        <div
          className="rounded-lg p-6"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <h2 className="text-lg font-semibold mb-4" style={{ color: 'rgb(243, 244, 246)' }}>
            Harm Domains
          </h2>
          <div className="flex flex-wrap gap-2">
            {signal.harm_domains.map(domain => (
              <span
                key={domain}
                className="px-3 py-1 rounded-full text-sm font-medium"
                style={{
                  backgroundColor: (harmDomainColors[domain] || 'rgb(107, 114, 128)') + '20',
                  color: harmDomainColors[domain] || 'rgb(243, 244, 246)',
                  border: `1px solid ${harmDomainColors[domain] || 'rgb(107, 114, 128)'}40`
                }}
              >
                {domain.replace('_', ' ')}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Silo Classifications */}
      <div
        className="rounded-lg p-6"
        style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
      >
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold" style={{ color: 'rgb(243, 244, 246)' }}>
            Silo Classifications
          </h2>
          <span className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
            {participatingSilos.length}/6 silos
          </span>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          {Object.entries(siloConfig).map(([code, config]) => {
            const classification = classifications?.classifications?.[code];
            const isActive = participatingSilos.includes(code);
            const Icon = config.icon;

            return (
              <div
                key={code}
                className="p-4 rounded-lg transition-all"
                style={{
                  backgroundColor: isActive ? config.color + '15' : 'rgb(17, 24, 39)',
                  border: `1px solid ${isActive ? config.color + '40' : 'rgb(55, 65, 81)'}`,
                  opacity: isActive ? 1 : 0.5
                }}
              >
                <div className="flex items-center gap-2 mb-2">
                  <Icon size={16} style={{ color: config.color }} />
                  <span className="font-medium" style={{ color: config.color }}>
                    {code}
                  </span>
                </div>
                <p className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
                  {config.label}
                </p>
                {classification && (
                  <div className="mt-2 text-xs" style={{ color: 'rgb(107, 114, 128)' }}>
                    <p>Domain: {classification.domain_classification || 'N/A'}</p>
                    <p>Confidence: {classification.confidence || 'N/A'}</p>
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {/* Convergence indicator */}
        <div className="mt-4 p-3 rounded-lg" style={{ backgroundColor: 'rgb(17, 24, 39)' }}>
          <div className="flex items-center justify-between">
            <span className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
              Pattern Eligible
            </span>
            <span
              className="text-sm font-medium"
              style={{ color: participatingSilos.length >= 3 ? 'rgb(34, 197, 94)' : 'rgb(234, 179, 8)' }}
            >
              {participatingSilos.length >= 3 ? 'Yes (3+ silos)' : `No (${participatingSilos.length}/3 silos)`}
            </span>
          </div>
        </div>
      </div>

      {/* TTPs */}
      {signal?.ttp_codes?.length > 0 && (
        <div
          className="rounded-lg p-6"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <h2 className="text-lg font-semibold mb-4" style={{ color: 'rgb(243, 244, 246)' }}>
            Mapped TTPs
          </h2>
          <div className="space-y-2">
            {signal.ttp_codes.map(ttp => (
              <div
                key={ttp}
                className="flex items-center gap-3 p-3 rounded-lg"
                style={{ backgroundColor: 'rgb(17, 24, 39)' }}
              >
                <Tag size={16} style={{ color: 'rgb(239, 68, 68)' }} />
                <span className="font-mono text-sm" style={{ color: 'rgb(243, 244, 246)' }}>
                  {ttp}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Constitutional Compliance */}
      {classifications?.constitutional_compliance && (
        <div
          className="rounded-lg p-6"
          style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
        >
          <h2 className="text-lg font-semibold mb-4" style={{ color: 'rgb(243, 244, 246)' }}>
            Constitutional Compliance
          </h2>
          <div className="grid grid-cols-2 gap-3">
            {Object.entries(classifications.constitutional_compliance).map(([article, status]) => (
              <div
                key={article}
                className="flex items-center gap-2 p-2 rounded"
                style={{ backgroundColor: 'rgb(17, 24, 39)' }}
              >
                <CheckCircle size={14} style={{ color: 'rgb(34, 197, 94)' }} />
                <span className="text-sm" style={{ color: 'rgb(156, 163, 175)' }}>
                  <span className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>{article}:</span> {status}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Provenance & Evidence Chain */}
      <div
        className="rounded-lg p-6"
        style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
      >
        <div className="flex items-center gap-2 mb-4">
          <History size={20} style={{ color: 'rgb(139, 92, 246)' }} />
          <h2 className="text-lg font-semibold" style={{ color: 'rgb(243, 244, 246)' }}>
            Provenance & Evidence Chain
          </h2>
        </div>

        {/* Signal Provenance */}
        {provenance ? (
          <div
            className="p-4 rounded-lg mb-4"
            style={{ backgroundColor: 'rgb(17, 24, 39)' }}
          >
            <div className="flex items-center gap-2 mb-2">
              <Link2 size={14} style={{ color: 'rgb(34, 197, 94)' }} />
              <span className="text-sm font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
                Signal Source
              </span>
            </div>
            <div className="grid grid-cols-2 gap-2 text-sm">
              {provenance.doc_id && (
                <div>
                  <span style={{ color: 'rgb(107, 114, 128)' }}>Document: </span>
                  <Link
                    to={`/documents/${provenance.doc_id}`}
                    className="hover:underline"
                    style={{ color: 'rgb(96, 165, 250)' }}
                  >
                    #{provenance.doc_id}
                  </Link>
                </div>
              )}
              {provenance.event_unit_id && (
                <div>
                  <span style={{ color: 'rgb(107, 114, 128)' }}>Event Unit: </span>
                  <span style={{ color: 'rgb(243, 244, 246)' }}>#{provenance.event_unit_id}</span>
                </div>
              )}
              {provenance.created_at && (
                <div>
                  <span style={{ color: 'rgb(107, 114, 128)' }}>Created: </span>
                  <span style={{ color: 'rgb(243, 244, 246)' }}>{new Date(provenance.created_at).toLocaleString()}</span>
                </div>
              )}
            </div>
          </div>
        ) : (
          <p className="text-sm" style={{ color: 'rgb(107, 114, 128)' }}>
            No signal provenance record available.
          </p>
        )}

        {/* TTP Provenance */}
        {ttpProvenance.length > 0 && (
          <div className="mt-4">
            <div className="flex items-center gap-2 mb-2">
              <Tag size={14} style={{ color: 'rgb(239, 68, 68)' }} />
              <span className="text-sm font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
                TTP Evidence ({ttpProvenance.length})
              </span>
            </div>
            <div className="space-y-2">
              {ttpProvenance.map((prov, idx) => (
                <div
                  key={idx}
                  className="p-3 rounded-lg"
                  style={{ backgroundColor: 'rgb(17, 24, 39)' }}
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-mono text-sm font-medium" style={{ color: 'rgb(239, 68, 68)' }}>
                      {prov.ttp_code || 'Unknown TTP'}
                    </span>
                    <span className="text-xs font-mono" style={{ color: 'rgb(107, 114, 128)' }}>
                      Hash: {prov.hash?.substring(0, 16)}...
                    </span>
                  </div>
                  {prov.proof_text && (
                    <div className="text-xs mb-2" style={{ color: 'rgb(156, 163, 175)' }}>
                      <span className="font-medium">Evidence: </span>
                      {prov.proof_text.length > 200 ? prov.proof_text.substring(0, 200) + '...' : prov.proof_text}
                    </div>
                  )}
                  {prov.rationale && (
                    <div className="text-xs" style={{ color: 'rgb(107, 114, 128)' }}>
                      <span className="font-medium">Rationale: </span>
                      {prov.rationale}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Navigation */}
      <div className="flex justify-between pt-4">
        <Link
          to="/signals"
          className="flex items-center gap-2 px-4 py-2 rounded-lg"
          style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(243, 244, 246)' }}
        >
          Back to Signals
        </Link>
        {signal?.doc_id && (
          <Link
            to={`/documents/${signal.doc_id}`}
            className="flex items-center gap-2 px-4 py-2 rounded-lg"
            style={{ backgroundColor: 'rgb(139, 92, 246)', color: 'white' }}
          >
            View Source Document
            <ChevronRight size={16} />
          </Link>
        )}
      </div>
    </div>
  );
}
