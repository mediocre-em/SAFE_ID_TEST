/**
 * Constitutional Compliance Component
 * Displays compliance status for all Constitutional Articles
 */

const ARTICLES = [
  { id: 'article_1', name: 'Article 1', title: 'Silo Independence', critical: true },
  { id: 'article_4', name: 'Article 4', title: 'Convergence Requirement', critical: true },
  { id: 'article_8', name: 'Article 8', title: 'Preserve Contradictions', critical: true },
  { id: 'article_9', name: 'Article 9', title: 'Minority Patterns', critical: false },
  { id: 'article_10', name: 'Article 10', title: 'Survivor Safety Override', critical: true },
  { id: 'module_3_f4', name: 'Module 3 F4', title: 'Pattern Maturity', critical: false },
  { id: 'module_6', name: 'Module 6', title: 'Non-Predictive', critical: true },
];

export function ConstitutionalCompliance({ compliance = {} }) {
  const getStatusIcon = (articleId) => {
    const value = compliance[articleId];
    if (!value) return '⚪';
    if (value.toLowerCase().includes('triggered') || value.toLowerCase().includes('violation')) {
      return '🔴';
    }
    return '🟢';
  };

  const getStatusColor = (articleId) => {
    const value = compliance[articleId];
    if (!value) return 'text-gray-500';
    if (value.toLowerCase().includes('triggered') || value.toLowerCase().includes('violation')) {
      return 'text-red-400';
    }
    return 'text-green-400';
  };

  const hasViolations = Object.values(compliance).some(
    v => v?.toLowerCase().includes('violation')
  );

  const hasTriggered = Object.values(compliance).some(
    v => v?.toLowerCase().includes('triggered')
  );

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold text-safe-purple">Constitutional Compliance</h2>
        {!hasViolations && (
          <span className="px-3 py-1 bg-green-400/10 text-green-400 text-sm rounded-full">
            Compliant
          </span>
        )}
        {hasViolations && (
          <span className="px-3 py-1 bg-red-400/10 text-red-400 text-sm rounded-full">
            Violations Detected
          </span>
        )}
      </div>

      {hasTriggered && (
        <div className="mb-4 p-3 bg-red-400/10 border border-red-400/30 rounded-lg">
          <div className="flex items-center gap-2 text-red-400 font-medium">
            <span>⚠️</span>
            <span>SAFETY OVERRIDE TRIGGERED</span>
          </div>
          <p className="text-sm text-red-300 mt-1">
            Article 10: Lethality markers detected. All other processing yields to survivor safety.
          </p>
        </div>
      )}

      <div className="space-y-2">
        {ARTICLES.map((article) => {
          const value = compliance[article.id];
          const status = getStatusIcon(article.id);
          const color = getStatusColor(article.id);

          return (
            <div
              key={article.id}
              className={`flex items-center justify-between p-3 rounded-lg ${
                article.critical ? 'bg-gray-900' : 'bg-gray-900/50'
              }`}
            >
              <div className="flex items-center gap-3">
                <span className="text-lg">{status}</span>
                <div>
                  <div className="font-medium flex items-center gap-2">
                    {article.name}
                    {article.critical && (
                      <span className="text-xs px-1.5 py-0.5 bg-safe-amber/20 text-safe-amber rounded">
                        Critical
                      </span>
                    )}
                  </div>
                  <div className="text-xs text-gray-500">{article.title}</div>
                </div>
              </div>
              <div className={`text-sm ${color} max-w-xs text-right`}>
                {value || 'Not checked'}
              </div>
            </div>
          );
        })}
      </div>

      {/* Module 6 Non-Predictive Check */}
      <div className="mt-4 pt-4 border-t border-gray-700">
        <div className="flex items-center justify-between text-sm">
          <span className="text-gray-400">Pattern-Level Only (Module 6)</span>
          <span className="text-green-400">No person_id in outputs</span>
        </div>
        <div className="text-xs text-gray-600 mt-1">
          Patterns describe behaviors at aggregate level, never predict individual outcomes.
        </div>
      </div>
    </div>
  );
}

export default ConstitutionalCompliance;
