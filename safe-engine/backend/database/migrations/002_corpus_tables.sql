-- =====================================================================
-- MIGRATION: Add corpus_run_results and pipeline_failures tables
-- Date: 2025-11-30
-- Phase 10: Corpus Runner and Batch Processing
-- =====================================================================

-- =============================================================================
-- CORPUS RUN RESULTS - Track batch processing runs
-- =============================================================================

CREATE TABLE IF NOT EXISTS corpus_run_results (
    id SERIAL PRIMARY KEY,
    run_label TEXT NOT NULL,                    -- e.g., "2025-11-30-initial"
    doc_id INTEGER REFERENCES documents(doc_id),
    source_path TEXT,                           -- Original file path
    intel_type TEXT,
    doc_type TEXT,
    jurisdiction TEXT,

    -- Timing
    started_at TIMESTAMP,
    finished_at TIMESTAMP,
    extract_ms INTEGER,
    unitise_ms INTEGER,
    signals_ms INTEGER,
    silos_ms INTEGER,
    ttps_ms INTEGER,
    patterns_ms INTEGER,
    total_ms INTEGER,

    -- Counts
    chunk_count INTEGER DEFAULT 0,
    event_unit_count INTEGER DEFAULT 0,
    signal_count INTEGER DEFAULT 0,
    pattern_count INTEGER DEFAULT 0,
    ttp_count INTEGER DEFAULT 0,

    -- Status
    status TEXT CHECK (status IN ('pending', 'processing', 'success', 'partial', 'failed')),
    failure_reason TEXT,

    -- Eval metrics (for gold docs)
    is_gold_doc BOOLEAN DEFAULT FALSE,
    signal_precision FLOAT,
    signal_recall FLOAT,
    q3_accuracy FLOAT,
    q4_accuracy FLOAT,
    ttp_precision FLOAT,

    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_corpus_run_label ON corpus_run_results(run_label);
CREATE INDEX IF NOT EXISTS idx_corpus_doc_id ON corpus_run_results(doc_id);
CREATE INDEX IF NOT EXISTS idx_corpus_status ON corpus_run_results(status);
CREATE INDEX IF NOT EXISTS idx_corpus_created ON corpus_run_results(created_at DESC);

-- =============================================================================
-- PIPELINE FAILURES - Track all failures for debugging
-- =============================================================================

CREATE TABLE IF NOT EXISTS pipeline_failures (
    id SERIAL PRIMARY KEY,
    doc_id INTEGER REFERENCES documents(doc_id),
    run_id INTEGER,                             -- processing_runs.run_id
    phase TEXT NOT NULL,                        -- 'extract','unitise','signals','silos','ttps','patterns'
    error_type TEXT NOT NULL,                   -- 'timeout','exception','bad_format','no_signals','oversized', etc
    error_message TEXT,
    stack_trace TEXT,                           -- Optional stack trace for debugging
    chunk_id INTEGER,                           -- If failure relates to specific chunk
    signal_id TEXT,                             -- If failure relates to specific signal
    retry_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_failures_doc ON pipeline_failures(doc_id);
CREATE INDEX IF NOT EXISTS idx_failures_phase ON pipeline_failures(phase);
CREATE INDEX IF NOT EXISTS idx_failures_error_type ON pipeline_failures(error_type);
CREATE INDEX IF NOT EXISTS idx_failures_created ON pipeline_failures(created_at DESC);

-- =============================================================================
-- VIEWS FOR ANALYSIS
-- =============================================================================

-- View: Corpus run summary by label
CREATE OR REPLACE VIEW corpus_run_summary AS
SELECT
    run_label,
    COUNT(*) as total_docs,
    COUNT(*) FILTER (WHERE status = 'success') as success_count,
    COUNT(*) FILTER (WHERE status = 'partial') as partial_count,
    COUNT(*) FILTER (WHERE status = 'failed') as failed_count,
    AVG(total_ms) as avg_total_ms,
    AVG(signal_count) as avg_signals,
    AVG(pattern_count) as avg_patterns,
    MIN(started_at) as run_started,
    MAX(finished_at) as run_finished
FROM corpus_run_results
GROUP BY run_label
ORDER BY run_started DESC;

-- View: Failure breakdown by phase
CREATE OR REPLACE VIEW failure_breakdown AS
SELECT
    phase,
    error_type,
    COUNT(*) as occurrence_count,
    COUNT(DISTINCT doc_id) as affected_docs
FROM pipeline_failures
GROUP BY phase, error_type
ORDER BY occurrence_count DESC;

-- View: Documents with most failures
CREATE OR REPLACE VIEW problematic_docs AS
SELECT
    d.doc_id,
    d.external_ref,
    d.doc_type,
    COUNT(pf.id) as failure_count,
    array_agg(DISTINCT pf.phase) as failed_phases,
    array_agg(DISTINCT pf.error_type) as error_types
FROM documents d
JOIN pipeline_failures pf ON d.doc_id = pf.doc_id
GROUP BY d.doc_id, d.external_ref, d.doc_type
ORDER BY failure_count DESC;

-- =============================================================================
-- COMMENTS
-- =============================================================================

COMMENT ON TABLE corpus_run_results IS 'Tracks batch processing runs for corpus documents - Phase 10';
COMMENT ON TABLE pipeline_failures IS 'Logs all pipeline failures for debugging and analysis - Phase 10';
COMMENT ON COLUMN corpus_run_results.run_label IS 'Human-readable label for batch run, e.g., 2025-11-30-batch1';
COMMENT ON COLUMN pipeline_failures.error_type IS 'Categorized error: timeout, exception, bad_format, no_signals, oversized, model_error, etc';
