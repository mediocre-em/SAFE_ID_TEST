-- =====================================================================
-- MIGRATION: Add eval_reports table for evaluation harness
-- Date: 2025-11-30
-- =====================================================================

-- Evaluation Reports table
-- Stores results of evaluation runs against gold standard documents
CREATE TABLE IF NOT EXISTS eval_reports (
    run_id SERIAL PRIMARY KEY,
    gold_doc_id TEXT NOT NULL,           -- Reference to gold document (e.g., "gold_001")
    db_doc_id INTEGER,                   -- Reference to documents.doc_id for the eval run
    model_version TEXT NOT NULL,         -- Model version used (e.g., "claude-3-5-sonnet")
    prompt_version TEXT NOT NULL,        -- Prompt version from version.json
    timestamp TIMESTAMP DEFAULT NOW(),

    -- Signal metrics
    signal_precision FLOAT NOT NULL,     -- TP / (TP + FP)
    signal_recall FLOAT NOT NULL,        -- TP / (TP + FN)

    -- Silo accuracy metrics
    q3_accuracy FLOAT,                   -- Q3 silo classification accuracy
    q4_accuracy FLOAT,                   -- Q4 silo classification accuracy

    -- TTP metrics
    ttp_precision FLOAT,                 -- TTP exact match precision
    ttp_recall FLOAT,                    -- TTP exact match recall

    -- Overall result
    passed BOOLEAN NOT NULL,             -- Did all metrics pass thresholds?

    -- Detailed results (JSON blob)
    diff_results JSONB,                  -- Full diff of expected vs generated

    -- Indexes
    CONSTRAINT valid_precision CHECK (signal_precision >= 0 AND signal_precision <= 1),
    CONSTRAINT valid_recall CHECK (signal_recall >= 0 AND signal_recall <= 1)
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_eval_reports_gold_doc ON eval_reports(gold_doc_id);
CREATE INDEX IF NOT EXISTS idx_eval_reports_timestamp ON eval_reports(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_eval_reports_passed ON eval_reports(passed);
CREATE INDEX IF NOT EXISTS idx_eval_reports_model ON eval_reports(model_version);
CREATE INDEX IF NOT EXISTS idx_eval_reports_prompt ON eval_reports(prompt_version);

-- View for latest eval per gold doc
CREATE OR REPLACE VIEW latest_eval_reports AS
SELECT DISTINCT ON (gold_doc_id) *
FROM eval_reports
ORDER BY gold_doc_id, timestamp DESC;

-- View for eval history with drift
CREATE OR REPLACE VIEW eval_drift AS
SELECT
    e1.run_id,
    e1.gold_doc_id,
    e1.timestamp,
    e1.signal_precision,
    e1.signal_recall,
    e1.ttp_precision,
    e1.passed,
    e1.signal_precision - COALESCE(e2.signal_precision, e1.signal_precision) as precision_drift,
    e1.signal_recall - COALESCE(e2.signal_recall, e1.signal_recall) as recall_drift
FROM eval_reports e1
LEFT JOIN LATERAL (
    SELECT signal_precision, signal_recall
    FROM eval_reports e2
    WHERE e2.gold_doc_id = e1.gold_doc_id
      AND e2.timestamp < e1.timestamp
    ORDER BY e2.timestamp DESC
    LIMIT 1
) e2 ON true
ORDER BY e1.timestamp DESC;

COMMENT ON TABLE eval_reports IS 'Stores evaluation metrics for gold document tests - Phase 9 eval harness';
COMMENT ON COLUMN eval_reports.diff_results IS 'JSON containing false positives, false negatives, TTP misses, etc.';
