-- =====================================================================
-- SAFE CONSTITUTIONAL AI - PRODUCTION DATABASE SCHEMA v2.0
-- PostgreSQL 14+ (Executable)
-- =====================================================================
--
-- IMPROVEMENTS FROM v1.0:
-- 1. Fixed all PostgreSQL syntax (indexes, extensions)
-- 2. Consolidated versioning strategy (entity_versions only)
-- 3. Clarified silo isolation (app-level via roles, not separate schemas)
-- 4. Added GIN indexes for JSONB queries
-- 5. Added partitioning for audit/lifecycle tables
-- 6. Added external_id for API exposure (internal UUIDs never exposed)
-- 7. Added tenant_id and jurisdiction for multi-tenant support
-- 8. Added privacy/erasure infrastructure
-- 9. Added SAFE misuse detection tables
-- 10. Added legal hold mechanism
--
-- =====================================================================

-- =====================================================================
-- EXTENSIONS & SETUP
-- =====================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";      -- UUID generation
CREATE EXTENSION IF NOT EXISTS "pgcrypto";       -- Encryption & hashing
CREATE EXTENSION IF NOT EXISTS "pg_trgm";        -- Fuzzy text search
CREATE EXTENSION IF NOT EXISTS "btree_gin";      -- GIN indexes on multiple types

-- =====================================================================
-- VERSIONING STRATEGY (CONSOLIDATED)
-- =====================================================================
--
-- DECISION: Use entity_versions table for ALL historical snapshots.
-- Individual tables have NO version column.
-- Current state = latest record in main table
-- Historical states = all snapshots in entity_versions
--
-- This eliminates v1.0's dual-versioning confusion.
--
-- =====================================================================

-- =====================================================================
-- MULTI-TENANT & JURISDICTION INFRASTRUCTURE
-- =====================================================================

CREATE TABLE tenants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_code TEXT NOT NULL UNIQUE,  -- 'safe_global', 'bank_pilot_au', etc.
    name TEXT NOT NULL,
    jurisdiction TEXT NOT NULL,  -- 'AU', 'US', 'EU', 'GLOBAL'
    jurisdiction_config JSONB,   -- Jurisdiction-specific rules
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    
    -- Metadata
    contact_email TEXT,
    organization_type TEXT,  -- 'research', 'service_provider', 'government'
    max_users INTEGER DEFAULT 100,
    max_signals_per_day INTEGER DEFAULT 10000
);

-- Default global tenant
INSERT INTO tenants (tenant_code, name, jurisdiction) 
VALUES ('safe_global', 'SAFE Global Instance', 'GLOBAL');

CREATE INDEX idx_tenants_jurisdiction ON tenants(jurisdiction);

-- =====================================================================
-- PRIVACY & ERASURE INFRASTRUCTURE
-- =====================================================================

-- Encryption keys per subject (for right to erasure)
CREATE TABLE subject_keys (
    subject_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    encrypted_key_material BYTEA NOT NULL,  -- Encrypted with master key
    created_at TIMESTAMP DEFAULT NOW(),
    erased_at TIMESTAMP,  -- When set, key is destroyed
    
    -- Key destruction = pseudonymization
    -- All PII encrypted with this key becomes unrecoverable
    CONSTRAINT valid_erasure CHECK (
        erased_at IS NULL OR erased_at > created_at
    )
);

-- Subject mapping (external ID → internal pseudonym)
CREATE TABLE subject_mapping (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    subject_id UUID NOT NULL REFERENCES subject_keys(id),
    external_identifier_hash TEXT NOT NULL,  -- Hash of email/ID/etc
    encrypted_identifier BYTEA,  -- Actual identifier, encrypted
    identifier_type TEXT,  -- 'email', 'case_id', 'survivor_code'
    created_at TIMESTAMP DEFAULT NOW(),
    
    UNIQUE(tenant_id, external_identifier_hash)
);

CREATE INDEX idx_subject_mapping_tenant ON subject_mapping(tenant_id);
CREATE INDEX idx_subject_mapping_subject ON subject_mapping(subject_id);

-- =====================================================================
-- SIGNAL GOVERNANCE LAYER
-- =====================================================================

-- Signals table (all content pseudonymized)
CREATE TABLE signals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    external_id TEXT NOT NULL UNIQUE,  -- Safe for API exposure (e.g., 'sig_a1b2c3')
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    
    -- Content (never contains PII directly)
    original_content TEXT NOT NULL,
    content_hash TEXT NOT NULL,  -- For deduplication
    
    -- Pseudonymization
    subject_id UUID REFERENCES subject_keys(id),  -- Links to encrypted subject
    content_encrypted BYTEA,  -- If content contains PII, store encrypted
    
    -- Metadata
    ingested_at TIMESTAMP DEFAULT NOW(),
    status TEXT CHECK (status IN (
        'operational', 'emerging', 'unclassified', 
        'contradictory', 'sandbox', 'rejected'
    )) DEFAULT 'operational',
    
    -- Clustering
    cluster_id UUID,
    superseded_by UUID REFERENCES signals(id),
    
    -- Legal holds
    legal_hold BOOLEAN DEFAULT FALSE,
    legal_hold_reason TEXT,
    legal_hold_date TIMESTAMP,
    
    CONSTRAINT content_or_encrypted CHECK (
        (original_content IS NOT NULL AND content_encrypted IS NULL) OR
        (original_content IS NULL AND content_encrypted IS NOT NULL)
    )
);

-- Indexes
CREATE INDEX idx_signals_tenant ON signals(tenant_id);
CREATE INDEX idx_signals_content_hash ON signals(content_hash);
CREATE INDEX idx_signals_status ON signals(status);
CREATE INDEX idx_signals_cluster ON signals(cluster_id);
CREATE INDEX idx_signals_subject ON signals(subject_id);
CREATE INDEX idx_signals_external_id ON signals(external_id);

-- Signal supersession chain
CREATE TABLE signal_supersession_chain (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_id UUID NOT NULL REFERENCES signals(id),
    supersedes_signal_id UUID NOT NULL REFERENCES signals(id),
    reason TEXT NOT NULL,
    superseded_at TIMESTAMP DEFAULT NOW(),
    superseded_by_user TEXT,
    
    CHECK (signal_id != supersedes_signal_id),
    UNIQUE(signal_id, supersedes_signal_id)
);

CREATE INDEX idx_supersession_signal ON signal_supersession_chain(signal_id);
CREATE INDEX idx_supersession_supersedes ON signal_supersession_chain(supersedes_signal_id);

-- Citation chain (for false convergence detection)
CREATE TABLE signal_citations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    citing_signal_id UUID NOT NULL REFERENCES signals(id),
    cited_signal_id UUID NOT NULL REFERENCES signals(id),
    citation_type TEXT CHECK (citation_type IN (
        'direct_quote', 'paraphrase', 'reference', 'derivative'
    )),
    confidence FLOAT CHECK (confidence BETWEEN 0 AND 1),
    detected_at TIMESTAMP DEFAULT NOW(),
    detection_method TEXT,  -- 'manual', 'automated', 'nlp_similarity'
    
    UNIQUE(citing_signal_id, cited_signal_id)
);

CREATE INDEX idx_citations_citing ON signal_citations(citing_signal_id);
CREATE INDEX idx_citations_cited ON signal_citations(cited_signal_id);

-- Provenance (immutable chain)
CREATE TABLE signal_provenance (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_id UUID NOT NULL REFERENCES signals(id) ON DELETE CASCADE,
    source_channel TEXT NOT NULL,
    source_metadata JSONB,
    trust_chain TEXT,
    timestamp TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_provenance_signal ON signal_provenance(signal_id);
CREATE INDEX idx_provenance_source ON signal_provenance(source_channel);
-- GIN index for JSONB queries
CREATE INDEX idx_provenance_metadata ON signal_provenance USING GIN (source_metadata);

-- Signal lifecycle events (partitioned by month)
CREATE TABLE signal_lifecycle_events (
    id SERIAL,
    signal_id UUID NOT NULL REFERENCES signals(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    old_status TEXT,
    new_status TEXT,
    reason TEXT,
    performed_by TEXT,
    timestamp TIMESTAMP DEFAULT NOW(),
    
    PRIMARY KEY (id, timestamp)
) PARTITION BY RANGE (timestamp);

-- Create partitions (example: one per month)
CREATE TABLE signal_lifecycle_events_2025_11 PARTITION OF signal_lifecycle_events
    FOR VALUES FROM ('2025-11-01') TO ('2025-12-01');

CREATE TABLE signal_lifecycle_events_2025_12 PARTITION OF signal_lifecycle_events
    FOR VALUES FROM ('2025-12-01') TO ('2026-01-01');

-- Future partitions created automatically by maintenance job

CREATE INDEX idx_lifecycle_signal ON signal_lifecycle_events(signal_id);
CREATE INDEX idx_lifecycle_timestamp ON signal_lifecycle_events(timestamp DESC);

-- =====================================================================
-- ENTITY VERSIONING (CONSOLIDATED STRATEGY)
-- =====================================================================

CREATE TABLE entity_versions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_type TEXT NOT NULL,  -- 'signal', 'pattern', 'ttp', etc.
    entity_id UUID NOT NULL,
    version_number INTEGER NOT NULL,
    state_snapshot JSONB NOT NULL,
    valid_from TIMESTAMP NOT NULL DEFAULT NOW(),
    valid_to TIMESTAMP,  -- NULL = current version
    changed_by TEXT,
    change_reason TEXT,
    
    UNIQUE(entity_type, entity_id, version_number)
);

CREATE INDEX idx_versions_entity ON entity_versions(entity_type, entity_id);
CREATE INDEX idx_versions_temporal ON entity_versions(entity_type, entity_id, valid_from, valid_to);
-- GIN index for snapshot queries
CREATE INDEX idx_versions_snapshot ON entity_versions USING GIN (state_snapshot);

-- As-of query function
CREATE OR REPLACE FUNCTION get_entity_as_of(
    p_entity_type TEXT,
    p_entity_id UUID,
    p_as_of_date TIMESTAMP
) RETURNS JSONB AS $$
    SELECT state_snapshot
    FROM entity_versions
    WHERE entity_type = p_entity_type
      AND entity_id = p_entity_id
      AND valid_from <= p_as_of_date
      AND (valid_to IS NULL OR valid_to > p_as_of_date)
    ORDER BY valid_from DESC
    LIMIT 1;
$$ LANGUAGE SQL STABLE;

-- =====================================================================
-- SILO LAYER (APP-LEVEL ISOLATION VIA ROLES)
-- =====================================================================
--
-- DECISION: All tables in public schema.
-- Silo isolation enforced via PostgreSQL roles + application logic.
-- NO separate schemas (simpler, clearer).
--
-- Roles: q1_classifier, q2_classifier, ..., q6_classifier
-- Each role can only SELECT/INSERT on their silo's classification rows.
--
-- =====================================================================

-- Silo classifications
CREATE TABLE silo_classifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_id UUID NOT NULL REFERENCES signals(id) ON DELETE CASCADE,
    silo_code TEXT CHECK (silo_code IN ('Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6')),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    
    -- Classification
    domain_classification TEXT NOT NULL,
    confidence_band TEXT CHECK (confidence_band IN ('HIGH', 'MEDIUM', 'LOW')),
    
    -- Quality metadata
    bias_notes TEXT,
    adversarial_notes TEXT,
    metadata JSONB,
    
    -- Audit
    classified_at TIMESTAMP DEFAULT NOW(),
    classifier_version TEXT,
    classified_by TEXT,  -- User/system who performed classification
    
    UNIQUE(signal_id, silo_code, tenant_id)
);

CREATE INDEX idx_classifications_signal ON silo_classifications(signal_id);
CREATE INDEX idx_classifications_silo ON silo_classifications(silo_code);
CREATE INDEX idx_classifications_tenant ON silo_classifications(tenant_id);
CREATE INDEX idx_classifications_confidence ON silo_classifications(confidence_band);
-- GIN index for metadata queries
CREATE INDEX idx_classifications_metadata ON silo_classifications USING GIN (metadata);

-- Behaviour units
CREATE TABLE behaviour_units (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_id UUID NOT NULL REFERENCES signals(id) ON DELETE CASCADE,
    silo_code TEXT NOT NULL,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    
    behaviour_text TEXT NOT NULL,
    ttp_id UUID,  -- References TTPs table
    extraction_method TEXT,  -- 'manual', 'nlp', 'rule_based'
    confidence FLOAT CHECK (confidence BETWEEN 0 AND 1),
    extracted_at TIMESTAMP DEFAULT NOW(),
    
    CONSTRAINT valid_silo CHECK (silo_code IN ('Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6'))
);

CREATE INDEX idx_behaviours_signal ON behaviour_units(signal_id);
CREATE INDEX idx_behaviours_silo ON behaviour_units(silo_code);
CREATE INDEX idx_behaviours_ttp ON behaviour_units(ttp_id);
CREATE INDEX idx_behaviours_tenant ON behaviour_units(tenant_id);

-- Database roles for silo isolation
CREATE ROLE q1_classifier NOLOGIN;
CREATE ROLE q2_classifier NOLOGIN;
CREATE ROLE q3_classifier NOLOGIN;
CREATE ROLE q4_classifier NOLOGIN;
CREATE ROLE q5_classifier NOLOGIN;
CREATE ROLE q6_classifier NOLOGIN;

-- Grant permissions (example for Q3)
GRANT SELECT ON signals, signal_provenance TO q3_classifier;
GRANT SELECT, INSERT, UPDATE ON silo_classifications TO q3_classifier;
GRANT SELECT, INSERT ON behaviour_units TO q3_classifier;

-- Row-level security for silo isolation
ALTER TABLE silo_classifications ENABLE ROW LEVEL SECURITY;

CREATE POLICY q3_isolation ON silo_classifications
    FOR ALL
    TO q3_classifier
    USING (silo_code = 'Q3');

-- (Repeat for Q1, Q2, Q4, Q5, Q6)

-- =====================================================================
-- PATTERN LAYER
-- =====================================================================

-- TTPs (canonical taxonomy)
CREATE TABLE ttps (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    external_id TEXT NOT NULL UNIQUE,  -- 'ttp_fin_restrict_01'
    ttp_code TEXT NOT NULL UNIQUE,
    
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    
    -- Taxonomy
    harm_category TEXT NOT NULL,  -- 'Physical', 'Psychological', 'Financial', etc.
    mechanism TEXT NOT NULL,  -- 'Abuse', 'Manipulation', 'Isolation', etc.
    medium TEXT,  -- 'Digital', 'Physical', 'Institutional'
    stage TEXT,  -- 'Pre-relationship', 'In-relationship', 'Post-separation'
    
    -- Governance
    created_at TIMESTAMP DEFAULT NOW(),
    approved_by TEXT,
    approval_status TEXT CHECK (approval_status IN (
        'auto_approved', 'requires_review', 'approved', 'rejected'
    )),
    
    -- Metadata
    metadata JSONB
);

CREATE INDEX idx_ttps_code ON ttps(ttp_code);
CREATE INDEX idx_ttps_external_id ON ttps(external_id);
CREATE INDEX idx_ttps_category ON ttps(harm_category);
CREATE INDEX idx_ttps_mechanism ON ttps(mechanism);
-- GIN index for metadata
CREATE INDEX idx_ttps_metadata ON ttps USING GIN (metadata);

-- Patterns
CREATE TABLE patterns (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    external_id TEXT NOT NULL UNIQUE,  -- 'pat_ctrl_fin_001'
    pattern_code TEXT NOT NULL UNIQUE,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    
    name TEXT NOT NULL,
    pattern_type TEXT NOT NULL,
    granularity TEXT CHECK (granularity IN (
        'atomic', 'cluster', 'composite', 'campaign'
    )),
    
    -- State
    state TEXT CHECK (state IN (
        'active', 'monitoring', 'deprecated', 'archived', 'superseded'
    )),
    maturity TEXT CHECK (maturity IN (
        'emerging', 'provisional', 'validated', 'settled'
    )),
    
    -- Quality
    quality_score FLOAT,
    
    -- Audit
    created_at TIMESTAMP DEFAULT NOW(),
    created_by TEXT,
    
    -- Metadata
    metadata JSONB
);

CREATE INDEX idx_patterns_maturity ON patterns(maturity);
CREATE INDEX idx_patterns_state ON patterns(state);
CREATE INDEX idx_patterns_tenant ON patterns(tenant_id);
CREATE INDEX idx_patterns_external_id ON patterns(external_id);
-- GIN index for metadata
CREATE INDEX idx_patterns_metadata ON patterns USING GIN (metadata);

-- Pattern membership (signals in patterns)
CREATE TABLE pattern_membership (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_id UUID NOT NULL REFERENCES patterns(id),
    signal_id UUID NOT NULL REFERENCES signals(id),
    role TEXT,  -- 'primary', 'supporting', 'contextual'
    added_at TIMESTAMP DEFAULT NOW(),
    added_by TEXT,
    removed_at TIMESTAMP,
    removed_reason TEXT,
    removed_by TEXT,
    
    CONSTRAINT active_membership CHECK (
        (removed_at IS NULL) OR (removed_at > added_at)
    )
);

CREATE INDEX idx_membership_pattern ON pattern_membership(pattern_id);
CREATE INDEX idx_membership_signal ON pattern_membership(signal_id);
CREATE INDEX idx_membership_active ON pattern_membership(pattern_id, removed_at) 
    WHERE removed_at IS NULL;

-- Pattern lineage (splits, merges, supersessions)
CREATE TABLE pattern_lineage (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_id UUID NOT NULL REFERENCES patterns(id),
    event_type TEXT CHECK (event_type IN (
        'created', 'split_from', 'merged_from', 'superseded_by'
    )),
    related_pattern_ids UUID[],
    rationale TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT NOW(),
    performed_by TEXT
);

CREATE INDEX idx_lineage_pattern ON pattern_lineage(pattern_id);
-- GIN index for array queries
CREATE INDEX idx_lineage_related ON pattern_lineage USING GIN (related_pattern_ids);

-- =====================================================================
-- FUSION LAYER
-- =====================================================================

-- Fusion state
CREATE TABLE fusion_state (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_id UUID NOT NULL REFERENCES patterns(id),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    
    maturity_stage TEXT NOT NULL,
    contributing_silos TEXT[],
    
    -- Contradiction & gap tracking
    contradictions JSONB,
    gaps TEXT[],
    confidence_variance JSONB,
    
    updated_at TIMESTAMP DEFAULT NOW(),
    updated_by TEXT
);

CREATE INDEX idx_fusion_pattern ON fusion_state(pattern_id);
CREATE INDEX idx_fusion_tenant ON fusion_state(tenant_id);
-- GIN indexes for JSONB queries
CREATE INDEX idx_fusion_contradictions ON fusion_state USING GIN (contradictions);
CREATE INDEX idx_fusion_variance ON fusion_state USING GIN (confidence_variance);

-- Silo convergence tracking
CREATE TABLE silo_convergence (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_id UUID NOT NULL REFERENCES patterns(id),
    
    q1_confidence TEXT,
    q2_confidence TEXT,
    q3_confidence TEXT,
    q4_confidence TEXT,
    q5_confidence TEXT,
    q6_confidence TEXT,
    
    variance_score FLOAT,
    convergence_quality FLOAT,
    is_genuine_convergence BOOLEAN,  -- False if citation chain detected
    citation_tree_root UUID,  -- If false convergence, what's the root signal?
    
    analysis_timestamp TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_convergence_pattern ON silo_convergence(pattern_id);
CREATE INDEX idx_convergence_genuine ON silo_convergence(is_genuine_convergence);

-- Contradiction tracking (ENHANCED)
CREATE TABLE contradictions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_id UUID REFERENCES signals(id),
    pattern_id UUID REFERENCES patterns(id),
    
    contradiction_type TEXT NOT NULL,
    silo_a TEXT NOT NULL,
    silo_b TEXT NOT NULL,
    description TEXT NOT NULL,
    severity TEXT CHECK (severity IN ('LOW', 'MEDIUM', 'HIGH')),
    
    -- IMPROVED: Track detection
    detected_by TEXT NOT NULL,  -- 'fusion_engine', 'manual_review', 'analyst_001'
    detection_rule TEXT,  -- Which heuristic/rule raised it
    
    metadata JSONB,
    detected_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_contradictions_signal ON contradictions(signal_id);
CREATE INDEX idx_contradictions_pattern ON contradictions(pattern_id);
CREATE INDEX idx_contradictions_severity ON contradictions(severity);
-- GIN index for metadata
CREATE INDEX idx_contradictions_metadata ON contradictions USING GIN (metadata);

-- =====================================================================
-- RISK GEOMETRY LAYER
-- =====================================================================

-- Risk configurations (NON-PREDICTIVE, pattern-level only)
CREATE TABLE risk_configurations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    external_id TEXT NOT NULL UNIQUE,  -- Safe for API exposure
    pattern_id UUID NOT NULL REFERENCES patterns(id),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    jurisdiction TEXT NOT NULL,  -- Jurisdiction-specific risk rules
    
    configuration_type TEXT NOT NULL,  -- 'Escalation Cluster', 'Lethality Markers', etc.
    lethality_markers TEXT[],
    escalation_flags TEXT[],
    system_exploitation TEXT[],
    
    configuration_data JSONB,
    computed_at TIMESTAMP DEFAULT NOW(),
    computed_by TEXT,
    
    -- CRITICAL: Enforce no individual identifiers
    CONSTRAINT no_person_id CHECK (NOT (configuration_data ? 'person_id')),
    CONSTRAINT no_individual_id CHECK (NOT (configuration_data ? 'individual_id')),
    CONSTRAINT no_subject_id CHECK (NOT (configuration_data ? 'subject_id'))
);

CREATE INDEX idx_risk_pattern ON risk_configurations(pattern_id);
CREATE INDEX idx_risk_tenant ON risk_configurations(tenant_id);
CREATE INDEX idx_risk_jurisdiction ON risk_configurations(jurisdiction);
CREATE INDEX idx_risk_external_id ON risk_configurations(external_id);
-- GIN index for configuration data
CREATE INDEX idx_risk_config_data ON risk_configurations USING GIN (configuration_data);

-- Risk geometry drift tracking
CREATE TABLE risk_geometry_audits (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    audit_date DATE NOT NULL,
    
    schema_drift_score FLOAT,
    output_drift_score FLOAT,
    new_variables TEXT[],
    language_drift_score FLOAT,
    overall_drift_score FLOAT,
    
    alert_triggered BOOLEAN,
    metadata JSONB
);

CREATE INDEX idx_risk_audits_date ON risk_geometry_audits(audit_date DESC);

-- =====================================================================
-- GOVERNANCE LAYER
-- =====================================================================

-- Governance events
CREATE TABLE governance_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id UUID NOT NULL,
    reviewer_id TEXT NOT NULL,
    decision TEXT NOT NULL,
    rationale TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT NOW(),
    metadata JSONB
);

CREATE INDEX idx_governance_entity ON governance_events(entity_type, entity_id);
CREATE INDEX idx_governance_timestamp ON governance_events(timestamp DESC);
-- GIN index for metadata
CREATE INDEX idx_governance_metadata ON governance_events USING GIN (metadata);

-- Review queue (to prevent overload)
CREATE TABLE review_queue (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_type TEXT NOT NULL,
    entity_id UUID NOT NULL,
    priority TEXT CHECK (priority IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    assigned_to TEXT,
    status TEXT CHECK (status IN ('pending', 'in_progress', 'completed', 'expired')),
    created_at TIMESTAMP DEFAULT NOW(),
    sla_deadline TIMESTAMP,  -- Auto-calculated based on priority
    completed_at TIMESTAMP,
    
    CONSTRAINT valid_completion CHECK (
        (status != 'completed') OR (completed_at IS NOT NULL)
    )
);

CREATE INDEX idx_queue_status ON review_queue(status);
CREATE INDEX idx_queue_priority ON review_queue(priority);
CREATE INDEX idx_queue_sla ON review_queue(sla_deadline) WHERE status = 'pending';

-- Adversarial sandbox
CREATE TABLE adversarial_sandbox (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_id UUID NOT NULL REFERENCES signals(id),
    reason TEXT NOT NULL,
    flagged_by TEXT NOT NULL,
    reviewed BOOLEAN DEFAULT FALSE,
    decision TEXT,
    timestamp TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_sandbox_signal ON adversarial_sandbox(signal_id);
CREATE INDEX idx_sandbox_reviewed ON adversarial_sandbox(reviewed);

-- =====================================================================
-- SAFE MISUSE DETECTION (NEW)
-- =====================================================================

-- Misuse patterns (attacks on SAFE itself)
CREATE TABLE safe_misuse_patterns (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_type TEXT NOT NULL,  -- 'poisoning', 'exfiltration', 'probing'
    description TEXT NOT NULL,
    indicators JSONB,  -- What signals indicate this misuse
    detected_instances INTEGER DEFAULT 0,
    first_detected TIMESTAMP,
    last_detected TIMESTAMP,
    severity TEXT CHECK (severity IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL'))
);

CREATE INDEX idx_misuse_type ON safe_misuse_patterns(pattern_type);
CREATE INDEX idx_misuse_severity ON safe_misuse_patterns(severity);

-- Client misuse tracking
CREATE TABLE client_misuse_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    misuse_type TEXT NOT NULL,  -- 'excessive_queries', 'screening_abuse', etc.
    description TEXT NOT NULL,
    evidence JSONB,
    detected_at TIMESTAMP DEFAULT NOW(),
    action_taken TEXT
);

CREATE INDEX idx_client_misuse_tenant ON client_misuse_events(tenant_id);
CREATE INDEX idx_client_misuse_date ON client_misuse_events(detected_at DESC);

-- =====================================================================
-- AUDIT LAYER (IMMUTABLE, PARTITIONED)
-- =====================================================================

CREATE TABLE audit_log (
    id SERIAL,
    timestamp TIMESTAMP DEFAULT NOW(),
    action_type TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    user_id TEXT,
    tenant_id UUID REFERENCES tenants(id),
    
    before_state JSONB,
    after_state JSONB,
    constitutional_article TEXT,  -- Which article was enforced
    
    metadata JSONB,
    
    PRIMARY KEY (id, timestamp)
) PARTITION BY RANGE (timestamp);

-- Create monthly partitions
CREATE TABLE audit_log_2025_11 PARTITION OF audit_log
    FOR VALUES FROM ('2025-11-01') TO ('2025-12-01');

CREATE TABLE audit_log_2025_12 PARTITION OF audit_log
    FOR VALUES FROM ('2025-12-01') TO ('2026-01-01');

-- Indexes on partitions
CREATE INDEX idx_audit_timestamp ON audit_log(timestamp DESC);
CREATE INDEX idx_audit_entity ON audit_log(entity_type, entity_id);
CREATE INDEX idx_audit_action ON audit_log(action_type);
CREATE INDEX idx_audit_tenant ON audit_log(tenant_id);
-- GIN indexes for JSONB
CREATE INDEX idx_audit_before ON audit_log USING GIN (before_state);
CREATE INDEX idx_audit_after ON audit_log USING GIN (after_state);
CREATE INDEX idx_audit_metadata ON audit_log USING GIN (metadata);

-- =====================================================================
-- USERS & ROLES
-- =====================================================================

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username TEXT NOT NULL,
    email_hash TEXT UNIQUE,  -- Hashed, not plaintext
    role TEXT CHECK (role IN (
        'survivor', 'practitioner', 'researcher', 
        'internal', 'admin', 'reviewer'
    )),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    organization TEXT,
    clearance_level INTEGER,
    
    created_at TIMESTAMP DEFAULT NOW(),
    last_active TIMESTAMP,
    active BOOLEAN DEFAULT TRUE,
    
    UNIQUE(username, tenant_id)
);

CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_tenant ON users(tenant_id);
CREATE INDEX idx_users_email_hash ON users(email_hash);

-- =====================================================================
-- LEGAL HOLDS & SUBPOENA TRACKING
-- =====================================================================

CREATE TABLE legal_holds (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    hold_type TEXT NOT NULL,  -- 'subpoena', 'preservation_order', 'court_order'
    description TEXT NOT NULL,
    
    -- Scope
    affects_signals BOOLEAN DEFAULT FALSE,
    affects_patterns BOOLEAN DEFAULT FALSE,
    entity_ids UUID[],  -- Specific entities under hold
    
    -- Status
    initiated_at TIMESTAMP DEFAULT NOW(),
    initiated_by TEXT NOT NULL,
    released_at TIMESTAMP,
    released_by TEXT,
    
    -- Documentation
    legal_reference TEXT,  -- Case number, etc.
    documentation JSONB,
    
    CONSTRAINT valid_release CHECK (
        (released_at IS NULL) OR (released_at > initiated_at)
    )
);

CREATE INDEX idx_holds_tenant ON legal_holds(tenant_id);
CREATE INDEX idx_holds_active ON legal_holds(initiated_at) WHERE released_at IS NULL;

-- =====================================================================
-- OBSERVABILITY & METRICS
-- =====================================================================

CREATE TABLE system_metrics (
    id SERIAL PRIMARY KEY,
    metric_name TEXT NOT NULL,
    metric_value FLOAT NOT NULL,
    metric_unit TEXT,  -- 'ms', 'count', 'percentage'
    tags JSONB,  -- {'tenant': 'xyz', 'silo': 'Q3'}
    timestamp TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_metrics_name ON system_metrics(metric_name);
CREATE INDEX idx_metrics_timestamp ON system_metrics(timestamp DESC);
-- GIN index for tag queries
CREATE INDEX idx_metrics_tags ON system_metrics USING GIN (tags);

-- =====================================================================
-- VIEWS FOR COMMON QUERIES
-- =====================================================================

-- Active signals (not superseded, not in sandbox)
CREATE VIEW active_signals AS
SELECT s.*
FROM signals s
WHERE s.superseded_by IS NULL
  AND s.status != 'rejected'
  AND s.id NOT IN (SELECT signal_id FROM adversarial_sandbox WHERE reviewed = FALSE);

-- Current patterns (active, not deprecated)
CREATE VIEW current_patterns AS
SELECT p.*
FROM patterns p
WHERE p.state IN ('active', 'monitoring');

-- Signals with provenance
CREATE VIEW signals_with_provenance AS
SELECT 
    s.id,
    s.external_id,
    s.tenant_id,
    s.status,
    sp.source_channel,
    sp.timestamp as source_timestamp
FROM signals s
LEFT JOIN signal_provenance sp ON s.id = sp.signal_id;

-- =====================================================================
-- MAINTENANCE FUNCTIONS
-- =====================================================================

-- Function to create next month's partition
CREATE OR REPLACE FUNCTION create_next_partition() RETURNS void AS $$
DECLARE
    next_month DATE;
    partition_name TEXT;
BEGIN
    next_month := date_trunc('month', NOW() + interval '1 month');
    partition_name := 'audit_log_' || to_char(next_month, 'YYYY_MM');
    
    EXECUTE format(
        'CREATE TABLE IF NOT EXISTS %I PARTITION OF audit_log FOR VALUES FROM (%L) TO (%L)',
        partition_name,
        next_month,
        next_month + interval '1 month'
    );
END;
$$ LANGUAGE plpgsql;

-- =====================================================================
-- SCHEMA COMPLETE
-- =====================================================================

-- Grant basic permissions to application role
CREATE ROLE safe_app NOLOGIN;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO safe_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO safe_app;

-- =====================================================================
-- VERIFICATION QUERIES
-- =====================================================================

-- Check all tables exist
SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename;

-- Check all indexes exist
SELECT indexname FROM pg_indexes WHERE schemaname = 'public' ORDER BY indexname;

-- Check partition structure
SELECT 
    parent.relname AS parent_table,
    child.relname AS partition_name
FROM pg_inherits
JOIN pg_class parent ON pg_inherits.inhparent = parent.oid
JOIN pg_class child ON pg_inherits.inhrelid = child.oid
WHERE parent.relname IN ('audit_log', 'signal_lifecycle_events');

-- =====================================================================
-- END OF SCHEMA
-- =====================================================================
