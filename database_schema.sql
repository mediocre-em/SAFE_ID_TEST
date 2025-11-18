-- =====================================================================
-- SAFE INTELLIGENCE PLATFORM - DATABASE SCHEMA
-- PostgreSQL 14+
-- =====================================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable full-text search
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- =====================================================================
-- ENUMERATIONS
-- =====================================================================

-- Harm Mode: The fundamental nature of the harm
CREATE TYPE harm_mode AS ENUM ('abuse', 'exploitation', 'neglect');

-- Harm Mechanism: Method of delivery
CREATE TYPE harm_mechanism AS ENUM ('force', 'manipulation', 'withholding');

-- Harm Domain: Sphere of manifestation
CREATE TYPE harm_domain AS ENUM (
    'physical', 
    'psychological', 
    'technological', 
    'financial', 
    'social', 
    'legal', 
    'environmental', 
    'sexual'
);

-- Relationship Type: Context of harm
CREATE TYPE relationship_type AS ENUM (
    'intimate_partner',
    'family_parent_child',
    'family_sibling',
    'family_extended',
    'family_elder_abuse',
    'workplace_superior',
    'workplace_peer',
    'workplace_subordinate',
    'institutional_care',
    'institutional_education',
    'institutional_religious',
    'institutional_correctional',
    'institutional_government',
    'community_neighbor',
    'community_acquaintance',
    'stranger',
    'online_anonymous',
    'organized_network'
);

-- Lifecycle Phase: Harm lifecycle stages
CREATE TYPE lifecycle_phase AS ENUM (
    'formation',
    'discovery',
    'conditioning',
    'enforcement',
    'escalation',
    'entrapment',
    'crisis',
    'separation',
    'recidivism'
);

-- Harm Severity
CREATE TYPE harm_severity AS ENUM ('critical', 'high', 'medium', 'low');

-- Visibility: How observable
CREATE TYPE visibility AS ENUM ('overt', 'covert', 'hidden');

-- Intervention Leverage: Effectiveness
CREATE TYPE intervention_leverage AS ENUM ('critical', 'high', 'medium', 'low', 'minimal');

-- Legal Recognition
CREATE TYPE legal_recognition AS ENUM ('explicit', 'implied', 'partial', 'emerging', 'none');

-- Intelligence Stream
CREATE TYPE intelligence_stream AS ENUM ('legal', 'social', 'research', 'technical', 'threat', 'policy');

-- Review Status
CREATE TYPE review_status AS ENUM ('pending', 'in_progress', 'complete', 'validated', 'disputed');

-- Quality Rating
CREATE TYPE quality_rating AS ENUM ('gold', 'standard', 'poor');

-- =====================================================================
-- CORE TABLES
-- =====================================================================

-- Harm Patterns Table
CREATE TABLE harm_patterns (
    id VARCHAR(20) PRIMARY KEY,  -- SAFE-HP-XXXX
    name VARCHAR(255) NOT NULL UNIQUE,
    aliases TEXT[],  -- Array of alternative names
    summary TEXT,
    description TEXT,
    
    -- Behavioral Dimensions
    mode harm_mode NOT NULL,
    mechanism harm_mechanism NOT NULL,
    domains harm_domain[] NOT NULL,
    vector TEXT,
    objective TEXT,
    
    -- Lifecycle
    lifecycle_phases lifecycle_phase[],
    typical_emergence lifecycle_phase,
    escalation_indicator BOOLEAN DEFAULT FALSE,
    gateway_pattern BOOLEAN DEFAULT FALSE,
    
    -- Impact
    base_severity harm_severity DEFAULT 'medium',
    lethality_indicator BOOLEAN DEFAULT FALSE,
    lethality_multiplier DECIMAL(4,2) DEFAULT 1.0,
    primary_impacts TEXT[],
    secondary_impacts TEXT[],
    psychological_impact TEXT[],
    
    -- Detectability
    visibility visibility DEFAULT 'covert',
    observability VARCHAR(50),
    victim_awareness VARCHAR(50),
    detection_methods TEXT[],
    
    -- Keywords for detection
    keywords TEXT[] NOT NULL,
    behavioral_indicators TEXT[],
    overt_markers TEXT[],
    covert_markers TEXT[],
    digital_forensics TEXT[],
    
    -- Prevention & Response
    prevention_strategies TEXT[],
    response_protocols TEXT[],
    
    -- Platform-specific (for tech patterns)
    platforms TEXT[],
    technical_requirements TEXT[],
    technical_mitigations TEXT[],
    
    -- Evidence & Validation
    confidence_score DECIMAL(3,2) DEFAULT 0.5,
    first_documented VARCHAR(50),
    
    -- Demographics
    disproportionate_impact TEXT[],
    cultural_variations TEXT[],
    age_considerations TEXT,
    gender_patterns TEXT,
    
    -- Metadata
    version VARCHAR(10) DEFAULT '1.0',
    status VARCHAR(20) DEFAULT 'active',
    created_date TIMESTAMP DEFAULT NOW(),
    modified_date TIMESTAMP DEFAULT NOW(),
    created_by VARCHAR(100),
    notes TEXT,
    pattern_references TEXT[],
    
    -- Full-text search (will be created with trigger instead)
    search_vector tsvector
);

-- Contextual Manifestations (how pattern appears in different contexts)
CREATE TABLE contextual_manifestations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_id VARCHAR(20) REFERENCES harm_patterns(id) ON DELETE CASCADE,
    relationship_type relationship_type NOT NULL,
    
    typical_behaviors TEXT[],
    power_dynamic TEXT,
    harm_severity harm_severity,
    detectability visibility,
    
    legal_recognition legal_recognition,
    legal_framework TEXT[],
    
    escalation_risk DECIMAL(3,2),  -- 0.0 to 1.0
    intervention_actors TEXT[],
    
    documentation_requirements TEXT,
    systemic_barriers TEXT[],
    cultural_considerations TEXT[],
    notes TEXT,
    
    created_date TIMESTAMP DEFAULT NOW(),
    
    UNIQUE(pattern_id, relationship_type)
);

-- Intervention Opportunities
CREATE TABLE intervention_opportunities (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_id VARCHAR(20) REFERENCES harm_patterns(id) ON DELETE CASCADE,
    
    lifecycle_phase lifecycle_phase NOT NULL,
    actors TEXT[],
    actions TEXT[],
    leverage intervention_leverage,
    requirements TEXT[],
    barriers TEXT[],
    success_indicators TEXT[],
    cost_estimate TEXT,
    
    created_date TIMESTAMP DEFAULT NOW()
);

-- Intervention Leverage by Context and Phase
CREATE TABLE intervention_leverage_matrix (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    manifestation_id UUID REFERENCES contextual_manifestations(id) ON DELETE CASCADE,
    lifecycle_phase lifecycle_phase NOT NULL,
    leverage intervention_leverage NOT NULL,
    
    UNIQUE(manifestation_id, lifecycle_phase)
);

-- Pattern Relationships: Escalation Paths
CREATE TABLE escalation_paths (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    from_pattern_id VARCHAR(20) REFERENCES harm_patterns(id) ON DELETE CASCADE,
    to_pattern_id VARCHAR(20) REFERENCES harm_patterns(id) ON DELETE CASCADE,
    
    probability DECIMAL(3,2),  -- 0.0 to 1.0
    typical_timeframe VARCHAR(50),
    triggering_factors TEXT[],
    warning_signs TEXT[],
    intervention_opportunities TEXT[],
    evidence_sources TEXT[],
    
    created_date TIMESTAMP DEFAULT NOW(),
    
    UNIQUE(from_pattern_id, to_pattern_id)
);

-- Pattern Relationships: Co-Occurrence
CREATE TABLE pattern_co_occurrence (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_id_a VARCHAR(20) REFERENCES harm_patterns(id) ON DELETE CASCADE,
    pattern_id_b VARCHAR(20) REFERENCES harm_patterns(id) ON DELETE CASCADE,
    
    co_occurrence_rate DECIMAL(3,2),  -- 0.0 to 1.0
    temporal_relationship VARCHAR(50),  -- simultaneous, sequential, cyclical
    combined_risk_multiplier DECIMAL(4,2),
    evidence_sources TEXT[],
    
    created_date TIMESTAMP DEFAULT NOW(),
    
    CHECK (pattern_id_a < pattern_id_b),  -- Prevent duplicates
    UNIQUE(pattern_id_a, pattern_id_b)
);

-- Pattern Simple Relationships (for UI display)
CREATE TABLE pattern_relationships (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_id VARCHAR(20) REFERENCES harm_patterns(id) ON DELETE CASCADE,
    related_pattern_id VARCHAR(20) REFERENCES harm_patterns(id) ON DELETE CASCADE,
    relationship_type VARCHAR(50) NOT NULL,  -- 'co_occurs', 'escalates_to', 'gateway_to', 'substitutes_for', 'requires'
    
    created_date TIMESTAMP DEFAULT NOW(),
    
    UNIQUE(pattern_id, related_pattern_id, relationship_type)
);

-- Evidence Sources (detailed tracking)
CREATE TABLE evidence_sources (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_id VARCHAR(20) REFERENCES harm_patterns(id) ON DELETE CASCADE,
    
    source_type VARCHAR(50) NOT NULL,  -- legal, research, survivor, clinical, technical
    source_citation TEXT NOT NULL,
    source_url TEXT,
    confidence VARCHAR(20),  -- high, medium, low
    date_accessed DATE,
    notes TEXT,
    
    created_date TIMESTAMP DEFAULT NOW()
);

-- =====================================================================
-- INTELLIGENCE ITEMS
-- =====================================================================

CREATE TABLE intelligence_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- Basic Info
    title TEXT NOT NULL,
    description TEXT,
    source VARCHAR(255),
    source_type VARCHAR(100),
    stream intelligence_stream NOT NULL,
    
    -- Dating
    published_date TIMESTAMP,
    collected_date TIMESTAMP DEFAULT NOW(),
    
    -- Location
    country VARCHAR(100),
    jurisdiction VARCHAR(100),
    
    -- Context
    relationship_context relationship_type,
    
    -- Questions Framework (which of 6 questions does this address)
    questions_addressed TEXT[],  -- Q1, Q2, Q3, Q4, Q5, Q6
    
    -- Survivor Voice Level
    survivor_voice VARCHAR(50),  -- none, limited, moderate, extensive, primary
    
    -- Content
    full_text TEXT,
    summary TEXT,
    key_findings TEXT[],
    
    -- File reference
    file_reference TEXT,
    file_path TEXT,
    
    -- Metadata
    created_date TIMESTAMP DEFAULT NOW(),
    modified_date TIMESTAMP DEFAULT NOW(),
    created_by VARCHAR(100),
    
    -- Full-text search
    search_vector tsvector GENERATED ALWAYS AS (
        to_tsvector('english', 
            coalesce(title, '') || ' ' || 
            coalesce(description, '') || ' ' || 
            coalesce(summary, '') || ' ' ||
            coalesce(full_text, '')
        )
    ) STORED
);

-- Detected Patterns in Intelligence Items
CREATE TABLE intelligence_pattern_detections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    intelligence_item_id UUID REFERENCES intelligence_items(id) ON DELETE CASCADE,
    pattern_id VARCHAR(20) REFERENCES harm_patterns(id) ON DELETE CASCADE,
    
    -- Detection metadata
    confidence DECIMAL(3,2),  -- How confident in this detection (0.0 to 1.0)
    keyword_matches TEXT[],  -- Which keywords triggered detection
    context_excerpt TEXT,  -- Text surrounding detection
    
    -- Validation
    validated BOOLEAN DEFAULT FALSE,
    validated_by VARCHAR(100),
    validated_date TIMESTAMP,
    validation_notes TEXT,
    
    created_date TIMESTAMP DEFAULT NOW(),
    
    UNIQUE(intelligence_item_id, pattern_id)
);

-- Risk Assessments for Intelligence Items
CREATE TABLE risk_assessments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    intelligence_item_id UUID REFERENCES intelligence_items(id) ON DELETE CASCADE,
    
    base_risk_score DECIMAL(5,2),  -- 0.0 to 100.0
    lethality_risk DECIMAL(6,2),  -- Combined lethality multiplier
    risk_level VARCHAR(20),  -- CRITICAL, HIGH, MEDIUM, LOW
    escalation_probability DECIMAL(3,2),  -- 0.0 to 1.0
    intervention_urgency VARCHAR(20),  -- IMMEDIATE, URGENT, PRIORITY, ROUTINE
    
    reasoning TEXT,
    recommended_actions TEXT[],
    predicted_patterns TEXT[],  -- Pattern IDs likely to emerge
    
    calculated_date TIMESTAMP DEFAULT NOW(),
    calculated_by VARCHAR(100),
    
    -- Allow multiple assessments over time
    created_date TIMESTAMP DEFAULT NOW()
);

-- Case Metadata (for legal cases)
CREATE TABLE case_metadata (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    intelligence_item_id UUID REFERENCES intelligence_items(id) ON DELETE CASCADE UNIQUE,
    
    case_name TEXT,
    citation TEXT,
    court VARCHAR(255),
    judge TEXT,
    case_date DATE,
    outcome VARCHAR(100),
    sentence TEXT,
    
    created_date TIMESTAMP DEFAULT NOW()
);

-- =====================================================================
-- REVIEW & QUALITY CONTROL
-- =====================================================================

CREATE TABLE review_metadata (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    intelligence_item_id UUID REFERENCES intelligence_items(id) ON DELETE CASCADE UNIQUE,
    
    -- Review Status
    review_status review_status DEFAULT 'pending',
    reviewer VARCHAR(100),
    review_date TIMESTAMP,
    
    -- Quality
    confidence_score DECIMAL(3,2) DEFAULT 0.5,  -- 0.0 to 1.0
    quality_rating quality_rating,
    
    -- Validation flags
    patterns_validated BOOLEAN DEFAULT FALSE,
    context_validated BOOLEAN DEFAULT FALSE,
    sources_validated BOOLEAN DEFAULT FALSE,
    risk_validated BOOLEAN DEFAULT FALSE,
    
    -- Expert review
    needs_expert_review BOOLEAN DEFAULT FALSE,
    expert_type_needed VARCHAR(100),  -- legal, medical, tech, advocate
    expert_reviewer VARCHAR(100),
    expert_review_date TIMESTAMP,
    expert_notes TEXT,
    
    -- Review notes
    review_notes TEXT,
    
    created_date TIMESTAMP DEFAULT NOW(),
    modified_date TIMESTAMP DEFAULT NOW()
);

-- Review History (audit trail)
CREATE TABLE review_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    intelligence_item_id UUID REFERENCES intelligence_items(id) ON DELETE CASCADE,
    
    reviewer VARCHAR(100) NOT NULL,
    action VARCHAR(50) NOT NULL,  -- reviewed, updated, disputed, validated, expert_reviewed
    
    confidence_before DECIMAL(3,2),
    confidence_after DECIMAL(3,2),
    
    changes JSONB,  -- Store what changed
    notes TEXT,
    
    created_date TIMESTAMP DEFAULT NOW()
);

-- =====================================================================
-- TAGS & LABELS
-- =====================================================================

CREATE TABLE tags (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL UNIQUE,
    category VARCHAR(50),  -- validation, quality, reviewer, issue, priority
    color VARCHAR(7),  -- Hex color for UI
    description TEXT,
    
    created_date TIMESTAMP DEFAULT NOW()
);

-- Intelligence Item Tags (many-to-many)
CREATE TABLE intelligence_item_tags (
    intelligence_item_id UUID REFERENCES intelligence_items(id) ON DELETE CASCADE,
    tag_id UUID REFERENCES tags(id) ON DELETE CASCADE,
    
    added_date TIMESTAMP DEFAULT NOW(),
    added_by VARCHAR(100),
    
    PRIMARY KEY (intelligence_item_id, tag_id)
);

-- Pattern Tags (many-to-many)
CREATE TABLE pattern_tags (
    pattern_id VARCHAR(20) REFERENCES harm_patterns(id) ON DELETE CASCADE,
    tag_id UUID REFERENCES tags(id) ON DELETE CASCADE,
    
    added_date TIMESTAMP DEFAULT NOW(),
    added_by VARCHAR(100),
    
    PRIMARY KEY (pattern_id, tag_id)
);

-- =====================================================================
-- USERS & AUTHENTICATION
-- =====================================================================

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,  -- bcrypt hash
    
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'analyst',  -- admin, analyst, reviewer, viewer
    organization VARCHAR(255),
    
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    
    last_login TIMESTAMP,
    created_date TIMESTAMP DEFAULT NOW(),
    modified_date TIMESTAMP DEFAULT NOW()
);

-- User Sessions (for JWT tokens)
CREATE TABLE user_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    token_hash TEXT NOT NULL,  -- SHA256 of JWT token
    
    created_date TIMESTAMP DEFAULT NOW(),
    expires_date TIMESTAMP NOT NULL,
    
    ip_address INET,
    user_agent TEXT
);

-- =====================================================================
-- ANALYTICS & STATISTICS
-- =====================================================================

-- Pattern Statistics (cached/pre-computed)
CREATE TABLE pattern_statistics (
    pattern_id VARCHAR(20) PRIMARY KEY REFERENCES harm_patterns(id) ON DELETE CASCADE,
    
    total_detections INTEGER DEFAULT 0,
    detection_by_stream JSONB,  -- {legal: 15, social: 23, ...}
    detection_by_context JSONB,  -- {ipv: 45, workplace: 12, ...}
    
    average_confidence DECIMAL(3,2),
    
    co_occurrence_count INTEGER DEFAULT 0,
    escalation_from_count INTEGER DEFAULT 0,
    escalation_to_count INTEGER DEFAULT 0,
    
    last_calculated TIMESTAMP DEFAULT NOW(),
    
    created_date TIMESTAMP DEFAULT NOW()
);

-- Stream Statistics (cached/pre-computed)
CREATE TABLE stream_statistics (
    stream intelligence_stream PRIMARY KEY,
    
    total_items INTEGER DEFAULT 0,
    total_patterns_detected INTEGER DEFAULT 0,
    unique_patterns_detected INTEGER DEFAULT 0,
    
    average_patterns_per_item DECIMAL(5,2),
    average_confidence DECIMAL(3,2),
    
    items_by_context JSONB,
    items_by_risk_level JSONB,
    
    last_calculated TIMESTAMP DEFAULT NOW(),
    
    created_date TIMESTAMP DEFAULT NOW()
);

-- =====================================================================
-- INDEXES FOR PERFORMANCE
-- =====================================================================

-- Harm Patterns
CREATE INDEX idx_harm_patterns_mode ON harm_patterns(mode);
CREATE INDEX idx_harm_patterns_mechanism ON harm_patterns(mechanism);
CREATE INDEX idx_harm_patterns_domains ON harm_patterns USING GIN(domains);
CREATE INDEX idx_harm_patterns_severity ON harm_patterns(base_severity);
CREATE INDEX idx_harm_patterns_lethality ON harm_patterns(lethality_indicator);
CREATE INDEX idx_harm_patterns_keywords ON harm_patterns USING GIN(keywords);
CREATE INDEX idx_harm_patterns_search ON harm_patterns USING GIN(search_vector);

-- Intelligence Items
CREATE INDEX idx_intelligence_items_stream ON intelligence_items(stream);
CREATE INDEX idx_intelligence_items_context ON intelligence_items(relationship_context);
CREATE INDEX idx_intelligence_items_published ON intelligence_items(published_date);
CREATE INDEX idx_intelligence_items_search ON intelligence_items USING GIN(search_vector);

-- Pattern Detections
CREATE INDEX idx_detections_item ON intelligence_pattern_detections(intelligence_item_id);
CREATE INDEX idx_detections_pattern ON intelligence_pattern_detections(pattern_id);
CREATE INDEX idx_detections_validated ON intelligence_pattern_detections(validated);

-- Review Metadata
CREATE INDEX idx_review_status ON review_metadata(review_status);
CREATE INDEX idx_review_quality ON review_metadata(quality_rating);
CREATE INDEX idx_review_needs_expert ON review_metadata(needs_expert_review) WHERE needs_expert_review = TRUE;

-- Pattern Relationships
CREATE INDEX idx_escalation_from ON escalation_paths(from_pattern_id);
CREATE INDEX idx_escalation_to ON escalation_paths(to_pattern_id);
CREATE INDEX idx_co_occurrence_a ON pattern_co_occurrence(pattern_id_a);
CREATE INDEX idx_co_occurrence_b ON pattern_co_occurrence(pattern_id_b);

-- Tags
CREATE INDEX idx_intelligence_tags ON intelligence_item_tags(intelligence_item_id);
CREATE INDEX idx_pattern_tags ON pattern_tags(pattern_id);

-- =====================================================================
-- FUNCTIONS & TRIGGERS
-- =====================================================================

-- Update modified_date on row update
CREATE OR REPLACE FUNCTION update_modified_date()
RETURNS TRIGGER AS $$
BEGIN
    NEW.modified_date = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply to relevant tables
CREATE TRIGGER update_harm_patterns_modified
    BEFORE UPDATE ON harm_patterns
    FOR EACH ROW
    EXECUTE FUNCTION update_modified_date();

CREATE TRIGGER update_intelligence_items_modified
    BEFORE UPDATE ON intelligence_items
    FOR EACH ROW
    EXECUTE FUNCTION update_modified_date();

CREATE TRIGGER update_review_metadata_modified
    BEFORE UPDATE ON review_metadata
    FOR EACH ROW
    EXECUTE FUNCTION update_modified_date();

-- =====================================================================
-- INITIAL DATA: STANDARD TAGS
-- =====================================================================

INSERT INTO tags (name, category, color, description) VALUES
-- Validation tags
('validated:patterns', 'validation', '#10b981', 'Harm patterns have been validated'),
('validated:context', 'validation', '#10b981', 'Relationship context has been validated'),
('validated:sources', 'validation', '#10b981', 'Sources have been validated'),
('validated:risk', 'validation', '#10b981', 'Risk assessment has been validated'),

-- Quality tags
('quality:gold', 'quality', '#fbbf24', 'Gold standard intelligence (A grade)'),
('quality:standard', 'quality', '#60a5fa', 'Standard quality intelligence (B/C grade)'),
('quality:poor', 'quality', '#ef4444', 'Poor quality intelligence (D/F grade)'),

-- Expert review tags
('needs:legal-expert', 'expert', '#f97316', 'Needs legal expert review'),
('needs:medical-expert', 'expert', '#f97316', 'Needs medical expert review'),
('needs:tech-expert', 'expert', '#f97316', 'Needs tech specialist review'),
('needs:advocate-review', 'expert', '#f97316', 'Needs DV advocate review'),

-- Reviewer tags
('reviewer:em', 'reviewer', '#8b5cf6', 'Reviewed by Em'),
('reviewer:advocate', 'reviewer', '#8b5cf6', 'Reviewed by DV advocate'),
('reviewer:legal', 'reviewer', '#8b5cf6', 'Reviewed by legal expert'),
('reviewer:tech', 'reviewer', '#8b5cf6', 'Reviewed by tech specialist'),

-- Issue tags
('disputed:patterns', 'issue', '#dc2626', 'Pattern detection is disputed'),
('disputed:context', 'issue', '#dc2626', 'Context identification is disputed'),
('disputed:risk', 'issue', '#dc2626', 'Risk assessment is disputed'),
('disputed:sources', 'issue', '#dc2626', 'Source credibility is disputed'),

-- Priority tags
('priority:high', 'priority', '#dc2626', 'High priority for review'),
('priority:demo', 'priority', '#7c3aed', 'Example for demos/presentations'),
('example:case-study', 'priority', '#7c3aed', 'Exemplary case study');

-- =====================================================================
-- VIEWS FOR COMMON QUERIES
-- =====================================================================

-- High-confidence, validated intelligence
CREATE VIEW validated_intelligence AS
SELECT 
    ii.*,
    rm.confidence_score,
    rm.quality_rating,
    rm.review_date
FROM intelligence_items ii
JOIN review_metadata rm ON ii.id = rm.intelligence_item_id
WHERE rm.review_status = 'validated'
  AND rm.confidence_score >= 0.8
  AND rm.patterns_validated = TRUE
  AND rm.context_validated = TRUE
  AND rm.sources_validated = TRUE;

-- Pattern detection summary
CREATE VIEW pattern_detection_summary AS
SELECT 
    hp.id,
    hp.name,
    hp.mode,
    hp.base_severity,
    hp.lethality_indicator,
    COUNT(ipd.id) as detection_count,
    AVG(ipd.confidence) as avg_detection_confidence,
    COUNT(DISTINCT ipd.intelligence_item_id) as unique_items
FROM harm_patterns hp
LEFT JOIN intelligence_pattern_detections ipd ON hp.id = ipd.pattern_id
GROUP BY hp.id, hp.name, hp.mode, hp.base_severity, hp.lethality_indicator;

-- Review queue
CREATE VIEW review_queue AS
SELECT 
    ii.id,
    ii.title,
    ii.stream,
    ii.collected_date,
    rm.review_status,
    rm.needs_expert_review,
    rm.expert_type_needed,
    COUNT(ipd.id) as patterns_detected
FROM intelligence_items ii
JOIN review_metadata rm ON ii.id = rm.intelligence_item_id
LEFT JOIN intelligence_pattern_detections ipd ON ii.id = ipd.intelligence_item_id
WHERE rm.review_status IN ('pending', 'in_progress')
GROUP BY ii.id, ii.title, ii.stream, ii.collected_date, rm.review_status, rm.needs_expert_review, rm.expert_type_needed
ORDER BY ii.collected_date DESC;

-- =====================================================================
-- COMMENTS
-- =====================================================================

COMMENT ON TABLE harm_patterns IS 'Core harm pattern definitions with multi-dimensional attributes';
COMMENT ON TABLE intelligence_items IS 'Intelligence items from all streams (legal, social, research, technical, threat, policy)';
COMMENT ON TABLE intelligence_pattern_detections IS 'Detected harm patterns in intelligence items';
COMMENT ON TABLE review_metadata IS 'Review status and quality control for intelligence items';
COMMENT ON TABLE pattern_relationships IS 'Relationships between harm patterns (escalation, co-occurrence, etc.)';
COMMENT ON TABLE contextual_manifestations IS 'How patterns manifest in different relationship contexts';
COMMENT ON TABLE intervention_opportunities IS 'Intervention points for each pattern';

-- =====================================================================
-- END OF SCHEMA
-- =====================================================================
