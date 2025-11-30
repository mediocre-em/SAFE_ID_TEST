/**
 * Silo Visualization Component
 * Displays the 6 independent silos with their classification states
 */

import { useState } from 'react';

const SILOS = [
  { id: 'Q1', name: 'Research', description: 'Rigorous Evidence', color: 'bg-silo-q1' },
  { id: 'Q2', name: 'Public Discourse', description: 'Media & Social', color: 'bg-silo-q2' },
  { id: 'Q3', name: 'Lived Experience', description: 'Survivor Testimony', color: 'bg-silo-q3' },
  { id: 'Q4', name: 'Perpetrator Tactics', description: 'TTPs & Behaviors', color: 'bg-silo-q4' },
  { id: 'Q5', name: 'System Enablement', description: 'Institutional Gaps', color: 'bg-silo-q5' },
  { id: 'Q6', name: 'Prevention', description: 'Interventions', color: 'bg-silo-q6' },
];

export function SiloVisualization({ fusionData }) {
  const [selectedSilo, setSelectedSilo] = useState(null);

  const getSiloStatus = (siloId) => {
    if (!fusionData?.silo_summary) return null;
    return fusionData.silo_summary[siloId];
  };

  const getConfidenceColor = (confidence) => {
    switch (confidence) {
      case 'HIGH': return 'text-green-400';
      case 'MEDIUM': return 'text-yellow-400';
      case 'LOW': return 'text-red-400';
      default: return 'text-gray-500';
    }
  };

  return (
    <div className="card">
      <h2 className="text-xl font-bold mb-4 text-safe-purple">Silo Independence</h2>
      <p className="text-sm text-gray-400 mb-4">
        Article 1: Each silo classifies independently. No cross-silo influence.
      </p>

      <div className="grid grid-cols-3 gap-4">
        {SILOS.map((silo) => {
          const status = getSiloStatus(silo.id);
          const isClassified = status?.status === 'classified';

          return (
            <button
              key={silo.id}
              onClick={() => setSelectedSilo(silo.id === selectedSilo ? null : silo.id)}
              className={`p-4 rounded-lg border-2 transition-all ${
                isClassified
                  ? `${silo.color} bg-opacity-20 border-current`
                  : 'bg-gray-800 border-gray-700 opacity-50'
              } ${selectedSilo === silo.id ? 'ring-2 ring-white' : ''}`}
            >
              <div className="font-bold text-lg">{silo.id}</div>
              <div className="text-sm font-medium">{silo.name}</div>
              <div className="text-xs text-gray-400 mt-1">{silo.description}</div>

              {isClassified && (
                <div className={`mt-2 text-xs ${getConfidenceColor(status.confidence)}`}>
                  {status.confidence} confidence
                </div>
              )}

              {!isClassified && (
                <div className="mt-2 text-xs text-gray-600">Not applicable</div>
              )}
            </button>
          );
        })}
      </div>

      {selectedSilo && getSiloStatus(selectedSilo) && (
        <div className="mt-4 p-4 bg-gray-900 rounded-lg">
          <h3 className="font-bold mb-2">{selectedSilo} Classification Details</h3>
          <pre className="text-xs text-gray-400 overflow-auto">
            {JSON.stringify(getSiloStatus(selectedSilo), null, 2)}
          </pre>
        </div>
      )}

      {fusionData?.convergence && (
        <div className="mt-4 pt-4 border-t border-gray-700">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-400">
              Participating Silos: {fusionData.convergence.participating_silos?.join(', ')}
            </span>
            <span className={`text-sm font-medium ${
              fusionData.convergence.silo_count >= 3 ? 'text-green-400' : 'text-yellow-400'
            }`}>
              {fusionData.convergence.silo_count}/6 silos
            </span>
          </div>
        </div>
      )}
    </div>
  );
}

export default SiloVisualization;
