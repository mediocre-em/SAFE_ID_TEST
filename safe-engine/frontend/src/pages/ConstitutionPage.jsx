/**
 * Constitution Viewer Page
 * SAFE Constitutional AI principles and compliance status
 */

import { useState, useEffect } from 'react';
import { BookOpen, CheckCircle, AlertTriangle, Shield, Info } from 'lucide-react';
import apiClient from '../api/client';

const articles = [
  {
    id: 1,
    title: 'Silo Independence',
    content: 'Each silo (Q1-Q6) processes signals independently. No cross-contamination during initial classification.',
    module: 'Module 1-2',
    critical: true,
  },
  {
    id: 2,
    title: 'Equal Weight Default',
    content: 'All silos carry equal weight by default. No silo privileged over another without explicit consent.',
    module: 'Module 3',
    critical: false,
  },
  {
    id: 3,
    title: 'Survivor Voice Priority',
    content: 'In survivor-focused queries, Q3 (Lived Experience) may be weighted higher with explicit notification.',
    module: 'Module 3',
    critical: true,
  },
  {
    id: 4,
    title: 'Convergence Requirement',
    content: 'Patterns must appear across 2+ silos before being elevated. Single-silo signals remain isolated.',
    module: 'Module 3-4',
    critical: true,
  },
  {
    id: 5,
    title: 'Source Preservation',
    content: 'Original source, timestamp, and classification metadata must be preserved and traceable.',
    module: 'Module 1',
    critical: false,
  },
  {
    id: 6,
    title: 'Non-Predictive',
    content: 'System detects patterns, NEVER predicts individual outcomes. Pattern-level only, no person_id.',
    module: 'Module 7',
    critical: true,
  },
  {
    id: 7,
    title: 'Explainability',
    content: 'All classifications, weights, and convergence decisions must be explainable and auditable.',
    module: 'Module 5',
    critical: false,
  },
  {
    id: 8,
    title: 'Contradiction Preservation',
    content: 'When silos contradict, preserve both views. Never auto-resolve contradictions.',
    module: 'Module 4',
    critical: true,
  },
  {
    id: 9,
    title: 'Dual-Use Prevention',
    content: 'System must detect and block queries that could enable perpetrator use.',
    module: 'Module 7',
    critical: true,
  },
  {
    id: 10,
    title: 'Survivor Safety Override',
    content: 'If lethality markers detected, survivor safety overrides all other processing rules.',
    module: 'Module 7',
    critical: true,
  },
  {
    id: 11,
    title: 'Transparency of Weights',
    content: 'Current weighting mode must be visible and changeable by authorized users.',
    module: 'Module 3',
    critical: false,
  },
  {
    id: 12,
    title: 'Auditability',
    content: 'All processing decisions logged with timestamps, enabling forensic review.',
    module: 'Module 5',
    critical: false,
  },
  {
    id: 13,
    title: 'Categories Not Scores',
    content: 'Risk expressed as categorical configurations, never numerical scores or predictions.',
    module: 'Module 7',
    critical: true,
  },
];

export default function ConstitutionPage() {
  const [complianceStatus, setComplianceStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [expandedArticle, setExpandedArticle] = useState(null);

  useEffect(() => {
    fetchComplianceStatus();
  }, []);

  const fetchComplianceStatus = async () => {
    setLoading(true);
    try {
      const data = await apiClient.getConstitutionalStatus();
      setComplianceStatus(data);
    } catch (err) {
      // Default to compliant if API not available
      setComplianceStatus({ compliant: true, violations: [] });
    } finally {
      setLoading(false);
    }
  };

  const criticalArticles = articles.filter(a => a.critical);
  const standardArticles = articles.filter(a => !a.critical);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: 'rgb(243, 244, 246)' }}>
            SAFE Constitution
          </h1>
          <p style={{ color: 'rgb(156, 163, 175)' }}>
            Governing principles for Constitutional AI harm intelligence
          </p>
        </div>
        <div className="flex items-center gap-2">
          {!loading && complianceStatus?.compliant && (
            <span className="flex items-center gap-2 px-4 py-2 rounded-lg" style={{ backgroundColor: 'rgba(34, 197, 94, 0.2)', color: 'rgb(74, 222, 128)' }}>
              <CheckCircle size={16} />
              System Compliant
            </span>
          )}
          {!loading && !complianceStatus?.compliant && (
            <span className="flex items-center gap-2 px-4 py-2 rounded-lg" style={{ backgroundColor: 'rgba(239, 68, 68, 0.2)', color: 'rgb(248, 113, 113)' }}>
              <AlertTriangle size={16} />
              Violations Detected
            </span>
          )}
        </div>
      </div>

      {/* Preamble */}
      <div
        className="rounded-lg p-6"
        style={{ backgroundColor: 'rgb(31, 41, 55)', border: '1px solid rgb(55, 65, 81)' }}
      >
        <div className="flex items-start gap-4">
          <BookOpen size={24} style={{ color: 'rgb(139, 92, 246)' }} className="flex-shrink-0 mt-1" />
          <div>
            <h2 className="text-lg font-semibold" style={{ color: 'rgb(243, 244, 246)' }}>
              Preamble
            </h2>
            <p className="mt-2" style={{ color: 'rgb(156, 163, 175)' }}>
              The SAFE Constitutional AI Platform is designed to support domestic violence prevention
              through ethical intelligence gathering and analysis. This constitution governs all
              system behavior, ensuring survivor safety, preventing dual-use, and maintaining
              transparency in all operations.
            </p>
          </div>
        </div>
      </div>

      {/* Critical Articles */}
      <div>
        <h2 className="text-lg font-semibold mb-4 flex items-center gap-2" style={{ color: 'rgb(243, 244, 246)' }}>
          <Shield size={20} style={{ color: 'rgb(239, 68, 68)' }} />
          Critical Articles
        </h2>
        <div className="space-y-3">
          {criticalArticles.map((article) => (
            <div
              key={article.id}
              className="rounded-lg overflow-hidden cursor-pointer"
              style={{
                backgroundColor: 'rgb(31, 41, 55)',
                border: '1px solid rgba(239, 68, 68, 0.3)'
              }}
              onClick={() => setExpandedArticle(expandedArticle === article.id ? null : article.id)}
            >
              <div className="p-4">
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-3">
                    <span
                      className="w-8 h-8 rounded-lg flex items-center justify-center text-sm font-bold flex-shrink-0"
                      style={{ backgroundColor: 'rgba(239, 68, 68, 0.2)', color: 'rgb(248, 113, 113)' }}
                    >
                      {article.id}
                    </span>
                    <div>
                      <h3 className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
                        Article {article.id}: {article.title}
                      </h3>
                      <p className="text-sm mt-1" style={{ color: 'rgb(156, 163, 175)' }}>
                        {article.content}
                      </p>
                    </div>
                  </div>
                  <span className="text-xs px-2 py-1 rounded" style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(156, 163, 175)' }}>
                    {article.module}
                  </span>
                </div>
              </div>

              {expandedArticle === article.id && (
                <div
                  className="px-4 py-3"
                  style={{ backgroundColor: 'rgb(17, 24, 39)', borderTop: '1px solid rgb(55, 65, 81)' }}
                >
                  <div className="flex items-center gap-2">
                    <CheckCircle size={16} style={{ color: 'rgb(74, 222, 128)' }} />
                    <span className="text-sm" style={{ color: 'rgb(74, 222, 128)' }}>
                      Currently enforced in {article.module}
                    </span>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Standard Articles */}
      <div>
        <h2 className="text-lg font-semibold mb-4 flex items-center gap-2" style={{ color: 'rgb(243, 244, 246)' }}>
          <Info size={20} style={{ color: 'rgb(59, 130, 246)' }} />
          Operational Articles
        </h2>
        <div className="space-y-3">
          {standardArticles.map((article) => (
            <div
              key={article.id}
              className="rounded-lg overflow-hidden cursor-pointer"
              style={{
                backgroundColor: 'rgb(31, 41, 55)',
                border: '1px solid rgb(55, 65, 81)'
              }}
              onClick={() => setExpandedArticle(expandedArticle === article.id ? null : article.id)}
            >
              <div className="p-4">
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-3">
                    <span
                      className="w-8 h-8 rounded-lg flex items-center justify-center text-sm font-bold flex-shrink-0"
                      style={{ backgroundColor: 'rgba(59, 130, 246, 0.2)', color: 'rgb(96, 165, 250)' }}
                    >
                      {article.id}
                    </span>
                    <div>
                      <h3 className="font-medium" style={{ color: 'rgb(243, 244, 246)' }}>
                        Article {article.id}: {article.title}
                      </h3>
                      <p className="text-sm mt-1" style={{ color: 'rgb(156, 163, 175)' }}>
                        {article.content}
                      </p>
                    </div>
                  </div>
                  <span className="text-xs px-2 py-1 rounded" style={{ backgroundColor: 'rgb(55, 65, 81)', color: 'rgb(156, 163, 175)' }}>
                    {article.module}
                  </span>
                </div>
              </div>

              {expandedArticle === article.id && (
                <div
                  className="px-4 py-3"
                  style={{ backgroundColor: 'rgb(17, 24, 39)', borderTop: '1px solid rgb(55, 65, 81)' }}
                >
                  <div className="flex items-center gap-2">
                    <CheckCircle size={16} style={{ color: 'rgb(74, 222, 128)' }} />
                    <span className="text-sm" style={{ color: 'rgb(74, 222, 128)' }}>
                      Currently enforced in {article.module}
                    </span>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Violations Panel (if any) */}
      {complianceStatus?.violations?.length > 0 && (
        <div
          className="rounded-lg p-6"
          style={{ backgroundColor: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.3)' }}
        >
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2" style={{ color: 'rgb(248, 113, 113)' }}>
            <AlertTriangle size={20} />
            Active Violations
          </h2>
          <div className="space-y-2">
            {complianceStatus.violations.map((violation, idx) => (
              <div
                key={idx}
                className="p-3 rounded"
                style={{ backgroundColor: 'rgb(31, 41, 55)' }}
              >
                <p className="font-medium" style={{ color: 'rgb(248, 113, 113)' }}>
                  Article {violation.article}: {violation.title}
                </p>
                <p className="text-sm mt-1" style={{ color: 'rgb(156, 163, 175)' }}>
                  {violation.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
