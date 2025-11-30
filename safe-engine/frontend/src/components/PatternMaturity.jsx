/**
 * Pattern Maturity Component
 * Visualizes the maturity lifecycle: Emerging → Provisional → Validated → Settled
 */

const MATURITY_LEVELS = [
  { id: 'EMERGING', label: 'Emerging', color: 'bg-maturity-emerging', minSilos: 1, description: 'Initial detection, <3 silos' },
  { id: 'PROVISIONAL', label: 'Provisional', color: 'bg-maturity-provisional', minSilos: 3, description: '3+ silos, meets minimum' },
  { id: 'VALIDATED', label: 'Validated', color: 'bg-maturity-validated', minSilos: 4, description: '4+ silos, strong convergence' },
  { id: 'SETTLED', label: 'Settled', color: 'bg-maturity-settled', minSilos: 5, description: '5+ silos + temporal stability' },
];

export function PatternMaturity({ maturity, convergenceLevel, siloCount }) {
  const currentIndex = MATURITY_LEVELS.findIndex(m => m.id === maturity);

  return (
    <div className="card">
      <h2 className="text-xl font-bold mb-4 text-safe-purple">Pattern Maturity</h2>
      <p className="text-sm text-gray-400 mb-4">
        Module 3 F4: Patterns progress through maturity levels based on cross-silo convergence.
      </p>

      {/* Maturity Progress Bar */}
      <div className="relative mb-6">
        <div className="flex justify-between mb-2">
          {MATURITY_LEVELS.map((level, idx) => (
            <div
              key={level.id}
              className={`flex flex-col items-center ${
                idx <= currentIndex ? 'opacity-100' : 'opacity-40'
              }`}
            >
              <div
                className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${
                  idx === currentIndex
                    ? `${level.color} text-white ring-2 ring-white`
                    : idx < currentIndex
                    ? `${level.color} text-white`
                    : 'bg-gray-700 text-gray-500'
                }`}
              >
                {idx + 1}
              </div>
              <div className="text-xs mt-1 text-center">{level.label}</div>
            </div>
          ))}
        </div>

        {/* Progress Line */}
        <div className="absolute top-4 left-4 right-4 h-0.5 bg-gray-700 -z-10">
          <div
            className="h-full bg-safe-purple transition-all duration-500"
            style={{ width: `${(currentIndex / (MATURITY_LEVELS.length - 1)) * 100}%` }}
          />
        </div>
      </div>

      {/* Current Status */}
      <div className="bg-gray-900 rounded-lg p-4">
        <div className="flex items-center justify-between mb-3">
          <span className="text-lg font-bold">
            Current: <span className={MATURITY_LEVELS[currentIndex]?.color?.replace('bg-', 'text-')}>
              {maturity || 'Unknown'}
            </span>
          </span>
          <span className={`maturity-badge ${MATURITY_LEVELS[currentIndex]?.color || 'bg-gray-700'}`}>
            {convergenceLevel || 'N/A'} Convergence
          </span>
        </div>

        <div className="text-sm text-gray-400">
          {MATURITY_LEVELS[currentIndex]?.description}
        </div>

        <div className="mt-3 pt-3 border-t border-gray-700">
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-400">Silo Count</span>
            <span className="font-mono">
              {siloCount}/6 silos
              {siloCount >= 3 && (
                <span className="text-green-400 ml-2">Pattern Eligible</span>
              )}
            </span>
          </div>
        </div>
      </div>

      {/* Next Level Requirements */}
      {currentIndex < MATURITY_LEVELS.length - 1 && (
        <div className="mt-4 p-3 bg-gray-900/50 rounded-lg border border-gray-700">
          <div className="text-sm text-gray-400">
            Next level: <span className="text-white">{MATURITY_LEVELS[currentIndex + 1]?.label}</span>
          </div>
          <div className="text-xs text-gray-500 mt-1">
            Requires: {MATURITY_LEVELS[currentIndex + 1]?.description}
          </div>
        </div>
      )}
    </div>
  );
}

export default PatternMaturity;
