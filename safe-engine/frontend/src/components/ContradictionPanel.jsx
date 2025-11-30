/**
 * Contradiction Panel Component
 * Article 8: Contradictions must be preserved, not resolved.
 */

export function ContradictionPanel({ contradictions = [] }) {
  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'HIGH': return 'text-red-400 bg-red-400/10 border-red-400/30';
      case 'MEDIUM': return 'text-yellow-400 bg-yellow-400/10 border-yellow-400/30';
      case 'LOW': return 'text-blue-400 bg-blue-400/10 border-blue-400/30';
      default: return 'text-gray-400 bg-gray-400/10 border-gray-400/30';
    }
  };

  const getTypeIcon = (type) => {
    switch (type) {
      case 'confidence_disagreement': return '⚖️';
      case 'evidence_source_tension': return '📊';
      case 'temporal_inconsistency': return '⏱️';
      default: return '❓';
    }
  };

  if (contradictions.length === 0) {
    return (
      <div className="card">
        <h2 className="text-xl font-bold mb-4 text-safe-purple">Contradictions</h2>
        <p className="text-sm text-gray-400 mb-4">
          Article 8: Contradictions are preserved, never collapsed or resolved.
        </p>
        <div className="bg-gray-900 rounded-lg p-6 text-center">
          <div className="text-gray-500 text-sm">No contradictions detected</div>
          <div className="text-gray-600 text-xs mt-2">All silos are in agreement</div>
        </div>
      </div>
    );
  }

  return (
    <div className="card">
      <h2 className="text-xl font-bold mb-4 text-safe-purple">
        Contradictions
        <span className="ml-2 text-sm font-normal text-safe-amber">
          ({contradictions.length} preserved)
        </span>
      </h2>
      <p className="text-sm text-gray-400 mb-4">
        Article 8: Contradictions are preserved, never collapsed or resolved.
      </p>

      <div className="space-y-3">
        {contradictions.map((contradiction, idx) => (
          <div
            key={contradiction.contradiction_id || idx}
            className={`rounded-lg border p-4 ${getSeverityColor(contradiction.severity)}`}
          >
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-2">
                <span className="text-xl">{getTypeIcon(contradiction.type)}</span>
                <div>
                  <div className="font-medium capitalize">
                    {contradiction.type?.replace(/_/g, ' ')}
                  </div>
                  <div className="text-xs opacity-70">
                    Severity: {contradiction.severity}
                  </div>
                </div>
              </div>
              <div className="text-xs px-2 py-1 rounded bg-gray-800/50">
                {contradiction.resolution_status || 'preserved'}
              </div>
            </div>

            {/* Silos Involved */}
            {(contradiction.high_confidence_silos || contradiction.low_confidence_silos) && (
              <div className="mt-3 flex gap-4 text-sm">
                {contradiction.high_confidence_silos?.length > 0 && (
                  <div>
                    <span className="text-gray-500">High confidence:</span>{' '}
                    <span className="text-green-400">
                      {contradiction.high_confidence_silos.join(', ')}
                    </span>
                  </div>
                )}
                {contradiction.low_confidence_silos?.length > 0 && (
                  <div>
                    <span className="text-gray-500">Low confidence:</span>{' '}
                    <span className="text-red-400">
                      {contradiction.low_confidence_silos.join(', ')}
                    </span>
                  </div>
                )}
              </div>
            )}

            {contradiction.silos_involved && (
              <div className="mt-3 text-sm">
                <span className="text-gray-500">Silos involved:</span>{' '}
                <span className="text-white">
                  {contradiction.silos_involved.join(' vs ')}
                </span>
              </div>
            )}

            {contradiction.description && (
              <div className="mt-3 text-sm text-gray-300">
                {contradiction.description}
              </div>
            )}

            {/* Constitutional Note */}
            {contradiction.constitutional_note && (
              <div className="mt-3 pt-3 border-t border-current/20 text-xs text-gray-500">
                {contradiction.constitutional_note}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Article 8 Reminder */}
      <div className="mt-4 p-3 bg-gray-900/50 rounded-lg border border-gray-700 text-xs text-gray-500">
        <strong className="text-safe-purple">Constitutional Note:</strong> These contradictions
        represent legitimate disagreements between knowledge domains. Per Article 8, they are
        preserved to maintain epistemic honesty and prevent premature consensus.
      </div>
    </div>
  );
}

export default ContradictionPanel;
