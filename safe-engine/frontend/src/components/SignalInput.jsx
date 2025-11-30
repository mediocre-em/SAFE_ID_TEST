/**
 * Signal Input Component
 * Allows submitting new signals for processing through the pipeline
 */

import { useState } from 'react';

export function SignalInput({ onSubmit, isLoading }) {
  const [content, setContent] = useState('');
  const [source, setSource] = useState('dashboard');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!content.trim()) return;
    onSubmit({ content: content.trim(), source });
    setContent('');
  };

  const exampleSignals = [
    {
      label: 'Research + Lived Experience',
      content: 'A 2024 study published in the Journal of Family Violence found that 72% of survivors reported experiencing financial control. I experienced this myself when my partner took control of all our bank accounts and gave me an allowance.',
    },
    {
      label: 'Coercive Control Pattern',
      content: 'He monitors my phone constantly, controls when I can see my family, and threatens to take the kids if I leave. Last week he hit me when I questioned him about money.',
    },
    {
      label: 'System Failure',
      content: 'The court ignored my protection order violations. The police said it was a civil matter. My lawyer told me to wait. Meanwhile he keeps showing up at my work.',
    },
  ];

  return (
    <div className="card">
      <h2 className="text-xl font-bold mb-4 text-safe-purple">Process New Signal</h2>
      <p className="text-sm text-gray-400 mb-4">
        Submit content for classification through all 6 silos, fusion, and pattern analysis.
      </p>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium mb-2">Signal Content</label>
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="Enter signal content for analysis..."
            rows={4}
            className="w-full px-4 py-3 bg-gray-900 border border-gray-700 rounded-lg focus:outline-none focus:border-safe-purple resize-none"
            disabled={isLoading}
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Source</label>
          <select
            value={source}
            onChange={(e) => setSource(e.target.value)}
            className="w-full px-4 py-2 bg-gray-900 border border-gray-700 rounded-lg focus:outline-none focus:border-safe-purple"
            disabled={isLoading}
          >
            <option value="dashboard">Dashboard</option>
            <option value="research">Research Import</option>
            <option value="survivor_testimony">Survivor Testimony</option>
            <option value="media">Media/News</option>
            <option value="practitioner">Practitioner Report</option>
          </select>
        </div>

        <button
          type="submit"
          disabled={!content.trim() || isLoading}
          className="w-full btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isLoading ? (
            <span className="flex items-center justify-center gap-2">
              <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              Processing through 6 silos...
            </span>
          ) : (
            'Process Signal'
          )}
        </button>
      </form>

      {/* Example Signals */}
      <div className="mt-6 pt-4 border-t border-gray-700">
        <div className="text-sm text-gray-400 mb-3">Example Signals:</div>
        <div className="space-y-2">
          {exampleSignals.map((example, idx) => (
            <button
              key={idx}
              onClick={() => setContent(example.content)}
              className="w-full text-left px-3 py-2 bg-gray-900/50 hover:bg-gray-900 rounded-lg text-sm transition-colors"
              disabled={isLoading}
            >
              <div className="font-medium text-safe-blue">{example.label}</div>
              <div className="text-gray-500 text-xs truncate">{example.content}</div>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

export default SignalInput;
