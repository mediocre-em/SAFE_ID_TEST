-- =====================================================================
-- SAFE CONSTITUTIONAL AI - PRODUCTION DATABASE SCHEMA v2.0 (FIXED)
-- PostgreSQL 14+ (Executable)
-- =====================================================================

-- =====================================================================
-- EXTENSIONS & SETUP
-- =====================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";      -- UUID generation
CREATE EXTENSION IF NOT EXISTS "pgcrypto";       -- Encryption & hashing
CREATE EXTENSION IF NOT EXISTS "pg_trgm";        -- Fuzzy text search
CREATE EXTENSION IF NOT EXISTS "btree_gin";      -- GIN indexes on multiple types

-- =====================================================================
-- MULTI-TENANT & JURISDICTION INFRASTRUCTURE
-- =====================================================================

CREATE TABLE tenants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    jurisdiction TEXT NOT NULL,
    jurisdiction_config JSONB,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    contact_email TEXT,
    organization_type TEXT,
    max_users INTEGER DEFAULT 100,
    max_signals_per_day INTEGER DEFAULT 10000
);

INSERT INTO tenants (tenant_code, name, jurisdiction)
VALUES ('safe_global', 'SAFE Global Instance', 'GLOBAL');

CREATE INDEX idx_tenants_jurisdiction ON tenants(jurisdiction);

-- =====================================================================
-- PRIVACY & ERASURE INFRASTRUCTURE
-- =====================================================================

CREATE TABLE subject_keys (
    subject_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    encrypted_key_material BYTEA NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    erased_at TIMESTAMP,
    CONSTRAINT valid_erasure CHECK (
        erased_at IS NULL OR erased_at > created_at
    )
);

CREATE TABLE subject_mapping (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    subject_id UUID NOT NULL REFERENCES subject_keys(subject_id),
    external_identifier_hash TEXT NOT NULL,
    encrypted_identifier BYTEA,
    identifier_type TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(tenant_id, external_identifier_hash)
);

CREATE INDEX idx_subject_mapping_tenant ON subject_mapping(tenant_id);
CREATE INDEX idx_subject_mapping_subject ON subject_mapping(subject_id);

-- =====================================================================
-- SIGNAL GOVERNANCE LAYER
-- =====================================================================

CREATE TABLE signals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    external_id TEXT NOT NULL UNIQUE,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    original_content TEXT,
    content_hash TEXT NOT NULL,
    subject_id UUID REFERENCES subject_keys(subject_id),
    content_encrypted BYTEA,
    ingested_at TIMESTAMP DEFAULT NOW(),
    status TEXT CHECK (status IN (
        'operational', 'emerging', 'unclassified',
        'contradictory', 'sandbox', 'rejected'
    )) DEFAULT 'operational',
    cluster_id UUID,
    superseded_by UUID REFERENCES signals(id),
    legal_hold BOOLEAN DEFAULT FALSE,
    legal_hold_reason TEXT,
    legal_hold_date TIMESTAMP
);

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
    detection_method TEXT,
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
CREATE INDEX idx_provenance_metadata ON signal_provenance USING GIN (source_metadata);

-- Signal lifecycle events (partitioned by month)
CREATE TABLE signal_lifecycle_events (
    id SERIAL,
    signal_id UUID NOT NULL,
    event_type TEXT NOT NULL,
    old_status TEXT,
    new_status TEXT,
    reason TEXT,
    performed_by TEXT,
    timestamp TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (id, timestamp)
) PARTITION BY RANGE (timestamp);

CREATE TABLE signal_lifecycle_events_2025_11 PARTITION OF signal_lifecycle_events
    FOR VALUES FROM ('2025-11-01') TO ('2025-12-01');

CREATE TABLE signal_lifecycle_events_2025_12 PARTITION OF signal_lifecycle_events
    FOR VALUES FROM ('2025-12-01') TO ('2026-01-01');

CREATE TABLE signal_lifecycle_events_2026_01 PARTITION OF signal_lifecycle_events
    FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');

CREATE INDEX idx_lifecycle_signal ON signal_lifecycle_events(signal_id);
CREATE INDEX idx_lifecycle_timestamp ON signal_lifecycle_events(timestamp DESC);

-- =====================================================================
-- ENTITY VERSIONING (CONSOLIDATED STRATEGY)
-- =====================================================================

CREATE TABLE entity_versions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_type TEXT NOT NULL,
    entity_id UUID NOT NULL,
    version_number INTEGER NOT NULL,
    state_snapshot JSONB NOT NULL,
    valid_from TIMESTAMP NOT NULL DEFAULT NOW(),
    valid_to TIMESTAMP,
    changed_by TEXT,
    change_reason TEXT,
    UNIQUE(entity_type, entity_id, version_number)
);

CREATE INDEX idx_versions_entity ON entity_versions(entity_type, entity_id);
CREATE INDEX idx_versions_temporal ON entity_versions(entity_type, entity_id, valid_from, valid_to);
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
-- SILO LAYER
-- =====================================================================

CREATE TABLE silo_classifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_id UUID NOT NULL REFERENCES signals(id) ON DELETE CASCADE,
    silo_code TEXT CHECK (silo_code IN ('Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6')),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    domain_classification TEXT NOT NULL,
    confidence_band TEXT CHECK (confidence_band IN ('HIGH', 'MEDIUM', 'LOW')),
    bias_notes TEXT,
    adversarial_notes TEXT,
    metadata JSONB,
    classified_at TIMESTAMP DEFAULT NOW(),
    classifier_version TEXT,
    classified_by TEXT,
    UNIQUE(signal_id, silo_code, tenant_id)
);

CREATE INDEX idx_classifications_signal ON silo_classifications(signal_id);
CREATE INDEX idx_classifications_silo ON silo_classifications(silo_code);
CREATE INDEX idx_classifications_tenant ON silo_classifications(tenant_id);
CREATE INDEX idx_classifications_confidence ON silo_classifications(confidence_band);
CREATE INDEX idx_classifications_metadata ON silo_classifications USING GIN (metadata);

-- Behaviour units
CREATE TABLE behaviour_units (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_id UUID NOT NULL REFERENCES signals(id) ON DELETE CASCADE,
    silo_code TEXT NOT NULL CHECK (silo_code IN ('Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q6')),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    behaviour_text TEXT NOT NULL,
    ttp_id UUID,
    extraction_method TEXT,
    confidence FLOAT CHECK (confidence BETWEEN 0 AND 1),
    extracted_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_behaviours_signal ON behaviour_units(signal_id);
CREATE INDEX idx_behaviours_silo ON behaviour_units(silo_code);
CREATE INDEX idx_behaviours_ttp ON behaviour_units(ttp_id);
CREATE INDEX idx_behaviours_tenant ON behaviour_units(tenant_id);

-- =====================================================================
-- PATTERN LAYER
-- =====================================================================

-- TTPs (canonical taxonomy)
CREATE TABLE ttps (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    external_id TEXT NOT NULL UNIQUE,
    ttp_code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    harm_category TEXT NOT NULL,
    mechanism TEXT NOT NULL,
    medium TEXT,
    stage TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    approved_by TEXT,
    approval_status TEXT CHECK (approval_status IN (
        'auto_approved', 'requires_review', 'approved', 'rejected'
    )),
    metadata JSONB
);

CREATE INDEX idx_ttps_code ON ttps(ttp_code);
CREATE INDEX idx_ttps_external_id ON ttps(external_id);
CREATE INDEX idx_ttps_category ON ttps(harm_category);
CREATE INDEX idx_ttps_mechanism ON ttps(mechanism);
CREATE INDEX idx_ttps_metadata ON ttps USING GIN (metadata);

-- Add foreign key constraint to behaviour_units now that ttps exists
ALTER TABLE behaviour_units ADD CONSTRAINT fk_behaviour_ttp FOREIGN KEY (ttp_id) REFERENCES ttps(id);

-- Patterns
CREATE TABLE patterns (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    external_id TEXT NOT NULL UNIQUE,
    pattern_code TEXT NOT NULL UNIQUE,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    name TEXT NOT NULL,
    pattern_type TEXT NOT NULL,
    granularity TEXT CHECK (granularity IN (
        'atomic', 'cluster', 'composite', 'campaign'
    )),
    state TEXT CHECK (state IN (
        'active', 'monitoring', 'deprecated', 'archived', 'superseded'
    )),
    maturity TEXT CHECK (maturity IN (
        'emerging', 'provisional', 'validated', 'settled'
    )),
    quality_score FLOAT,
    created_at TIMESTAMP DEFAULT NOW(),
    created_by TEXT,
    metadata JSONB
);

CREATE INDEX idx_patterns_maturity ON patterns(maturity);
CREATE INDEX idx_patterns_state ON patterns(state);
CREATE INDEX idx_patterns_tenant ON patterns(tenant_id);
CREATE INDEX idx_patterns_external_id ON patterns(external_id);
CREATE INDEX idx_patterns_metadata ON patterns USING GIN (metadata);

-- Pattern membership (signals in patterns)
CREATE TABLE pattern_membership (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_id UUID NOT NULL REFERENCES patterns(id),
    signal_id UUID NOT NULL REFERENCES signals(id),
    role TEXT,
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
CREATE INDEX idx_lineage_related ON pattern_lineage USING GIN (related_pattern_ids);

-- =====================================================================
-- FUSION LAYER
-- =====================================================================

CREATE TABLE fusion_state (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_id UUID NOT NULL REFERENCES patterns(id),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    maturity_stage TEXT NOT NULL,
    contributing_silos TEXT[],
    contradictions JSONB,
    gaps TEXT[],
    confidence_variance JSONB,
    updated_at TIMESTAMP DEFAULT NOW(),
    updated_by TEXT
);

CREATE INDEX idx_fusion_pattern ON fusion_state(pattern_id);
CREATE INDEX idx_fusion_tenant ON fusion_state(tenant_id);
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
    is_genuine_convergence BOOLEAN,
    citation_tree_root UUID,
    analysis_timestamp TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_convergence_pattern ON silo_convergence(pattern_id);
CREATE INDEX idx_convergence_genuine ON silo_convergence(is_genuine_convergence);

-- Contradiction tracking
CREATE TABLE contradictions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    signal_id UUID REFERENCES signals(id),
    pattern_id UUID REFERENCES patterns(id),
    contradiction_type TEXT NOT NULL,
    silo_a TEXT NOT NULL,
    silo_b TEXT NOT NULL,
    description TEXT NOT NULL,
    severity TEXT CHECK (severity IN ('LOW', 'MEDIUM', 'HIGH')),
    detected_by TEXT NOT NULL,
    detection_rule TEXT,
    metadata JSONB,
    detected_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_contradictions_signal ON contradictions(signal_id);
CREATE INDEX idx_contradictions_pattern ON contradictions(pattern_id);
CREATE INDEX idx_contradictions_severity ON contradictions(severity);
CREATE INDEX idx_contradictions_metadata ON contradictions USING GIN (metadata);

-- =====================================================================
-- RISK GEOMETRY LAYER
-- =====================================================================

CREATE TABLE risk_configurations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    external_id TEXT NOT NULL UNIQUE,
    pattern_id UUID NOT NULL REFERENCES patterns(id),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    jurisdiction TEXT NOT NULL,
    configuration_type TEXT NOT NULL,
    lethality_markers TEXT[],
    escalation_flags TEXT[],
    system_exploitation TEXT[],
    configuration_data JSONB,
    computed_at TIMESTAMP DEFAULT NOW(),
    computed_by TEXT,
    -- CRITICAL: Enforce no individual identifiers
    CONSTRAINT no_person_id CHECK (NOT (configuration_data ? 'person_id')),
    CONSTRAINT no_individual_id CHECK (NOT (configuration_data ? 'individual_id')),
    CONSTRAINT no_subject_id_in_config CHECK (NOT (configuration_data ? 'subject_id'))
);

CREATE INDEX idx_risk_pattern ON risk_configurations(pattern_id);
CREATE INDEX idx_risk_tenant ON risk_configurations(tenant_id);
CREATE INDEX idx_risk_jurisdiction ON risk_configurations(jurisdiction);
CREATE INDEX idx_risk_external_id ON risk_configurations(external_id);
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
CREATE INDEX idx_governance_metadata ON governance_events USING GIN (metadata);

-- Review queue
CREATE TABLE review_queue (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_type TEXT NOT NULL,
    entity_id UUID NOT NULL,
    priority TEXT CHECK (priority IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    assigned_to TEXT,
    status TEXT CHECK (status IN ('pending', 'in_progress', 'completed', 'expired')),
    created_at TIMESTAMP DEFAULT NOW(),
    sla_deadline TIMESTAMP,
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
-- SAFE MISUSE DETECTION
-- =====================================================================

CREATE TABLE safe_misuse_patterns (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_type TEXT NOT NULL,
    description TEXT NOT NULL,
    indicators JSONB,
    detected_instances INTEGER DEFAULT 0,
    first_detected TIMESTAMP,
    last_detected TIMESTAMP,
    severity TEXT CHECK (severity IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL'))
);

CREATE INDEX idx_misuse_type ON safe_misuse_patterns(pattern_type);
CREATE INDEX idx_misuse_severity ON safe_misuse_patterns(severity);

CREATE TABLE client_misuse_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    misuse_type TEXT NOT NULL,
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
    constitutional_article TEXT,
    metadata JSONB,
    PRIMARY KEY (id, timestamp)
) PARTITION BY RANGE (timestamp);

CREATE TABLE audit_log_2025_11 PARTITION OF audit_log
    FOR VALUES FROM ('2025-11-01') TO ('2025-12-01');

CREATE TABLE audit_log_2025_12 PARTITION OF audit_log
    FOR VALUES FROM ('2025-12-01') TO ('2026-01-01');

CREATE TABLE audit_log_2026_01 PARTITION OF audit_log
    FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');

CREATE INDEX idx_audit_timestamp ON audit_log(timestamp DESC);
CREATE INDEX idx_audit_entity ON audit_log(entity_type, entity_id);
CREATE INDEX idx_audit_action ON audit_log(action_type);
CREATE INDEX idx_audit_tenant ON audit_log(tenant_id);
CREATE INDEX idx_audit_before ON audit_log USING GIN (before_state);
CREATE INDEX idx_audit_after ON audit_log USING GIN (after_state);
CREATE INDEX idx_audit_metadata ON audit_log USING GIN (metadata);

-- =====================================================================
-- USERS & ROLES
-- =====================================================================

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username TEXT NOT NULL,
    email_hash TEXT UNIQUE,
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
    hold_type TEXT NOT NULL,
    description TEXT NOT NULL,
    affects_signals BOOLEAN DEFAULT FALSE,
    affects_patterns BOOLEAN DEFAULT FALSE,
    entity_ids UUID[],
    initiated_at TIMESTAMP DEFAULT NOW(),
    initiated_by TEXT NOT NULL,
    released_at TIMESTAMP,
    released_by TEXT,
    legal_reference TEXT,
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
    metric_unit TEXT,
    tags JSONB,
    timestamp TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_metrics_name ON system_metrics(metric_name);
CREATE INDEX idx_metrics_timestamp ON system_metrics(timestamp DESC);
CREATE INDEX idx_metrics_tags ON system_metrics USING GIN (tags);

-- =====================================================================
-- VIEWS FOR COMMON QUERIES
-- =====================================================================

CREATE VIEW active_signals AS
SELECT s.*
FROM signals s
WHERE s.superseded_by IS NULL
  AND s.status != 'rejected'
  AND s.id NOT IN (SELECT signal_id FROM adversarial_sandbox WHERE reviewed = FALSE);

CREATE VIEW current_patterns AS
SELECT p.*
FROM patterns p
WHERE p.state IN ('active', 'monitoring');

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
-- DATABASE ROLES FOR SILO ISOLATION
-- =====================================================================

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'q1_classifier') THEN
        CREATE ROLE q1_classifier NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'q2_classifier') THEN
        CREATE ROLE q2_classifier NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'q3_classifier') THEN
        CREATE ROLE q3_classifier NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'q4_classifier') THEN
        CREATE ROLE q4_classifier NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'q5_classifier') THEN
        CREATE ROLE q5_classifier NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'q6_classifier') THEN
        CREATE ROLE q6_classifier NOLOGIN;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'safe_app') THEN
        CREATE ROLE safe_app NOLOGIN;
    END IF;
END
$$;

-- Grant permissions to classifier roles
GRANT SELECT ON signals, signal_provenance TO q1_classifier, q2_classifier, q3_classifier, q4_classifier, q5_classifier, q6_classifier;
GRANT SELECT, INSERT, UPDATE ON silo_classifications TO q1_classifier, q2_classifier, q3_classifier, q4_classifier, q5_classifier, q6_classifier;
GRANT SELECT, INSERT ON behaviour_units TO q1_classifier, q2_classifier, q3_classifier, q4_classifier, q5_classifier, q6_classifier;

-- Row-level security for silo isolation
ALTER TABLE silo_classifications ENABLE ROW LEVEL SECURITY;

CREATE POLICY q1_isolation ON silo_classifications FOR ALL TO q1_classifier USING (silo_code = 'Q1');
CREATE POLICY q2_isolation ON silo_classifications FOR ALL TO q2_classifier USING (silo_code = 'Q2');
CREATE POLICY q3_isolation ON silo_classifications FOR ALL TO q3_classifier USING (silo_code = 'Q3');
CREATE POLICY q4_isolation ON silo_classifications FOR ALL TO q4_classifier USING (silo_code = 'Q4');
CREATE POLICY q5_isolation ON silo_classifications FOR ALL TO q5_classifier USING (silo_code = 'Q5');
CREATE POLICY q6_isolation ON silo_classifications FOR ALL TO q6_classifier USING (silo_code = 'Q6');

-- Grant basic permissions to application role
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO safe_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO safe_app;

-- =====================================================================
-- SCHEMA COMPLETE
-- =====================================================================
