-- Phase 11: Semantic Enrichment Tables
-- Topics and Systems for analyst-grade signal tagging

-- ============================================================================
-- TOPICS (Thematic categories for signals)
-- ============================================================================
CREATE TABLE IF NOT EXISTS topics (
    topic_id SERIAL PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Signal-Topic linking table
CREATE TABLE IF NOT EXISTS signal_topics (
    id SERIAL PRIMARY KEY,
    signal_id UUID NOT NULL REFERENCES signals(id) ON DELETE CASCADE,
    topic_id INTEGER NOT NULL REFERENCES topics(topic_id) ON DELETE CASCADE,
    confidence NUMERIC,
    source TEXT NOT NULL DEFAULT 'auto',  -- 'auto' or 'manual'
    created_by INTEGER,                    -- user_id when we have users table
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(signal_id, topic_id)
);

CREATE INDEX IF NOT EXISTS idx_signal_topics_signal_id ON signal_topics(signal_id);
CREATE INDEX IF NOT EXISTS idx_signal_topics_topic_id ON signal_topics(topic_id);

-- ============================================================================
-- SYSTEMS (Enabling systems that perpetrators abuse)
-- ============================================================================
CREATE TABLE IF NOT EXISTS systems (
    system_id SERIAL PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    category TEXT,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Signal-System linking table
CREATE TABLE IF NOT EXISTS signal_systems (
    id SERIAL PRIMARY KEY,
    signal_id UUID NOT NULL REFERENCES signals(id) ON DELETE CASCADE,
    system_id INTEGER NOT NULL REFERENCES systems(system_id) ON DELETE CASCADE,
    role TEXT,                             -- 'enabling', 'facilitating', 'targeted'
    notes TEXT,
    source TEXT NOT NULL DEFAULT 'auto',   -- 'auto' or 'manual'
    created_by INTEGER,                    -- user_id when we have users table
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(signal_id, system_id)
);

CREATE INDEX IF NOT EXISTS idx_signal_systems_signal_id ON signal_systems(signal_id);
CREATE INDEX IF NOT EXISTS idx_signal_systems_system_id ON signal_systems(system_id);

-- ============================================================================
-- SEED DATA: Starter Topics
-- ============================================================================
INSERT INTO topics (code, name, description) VALUES
    ('NFS', 'Non-Fatal Strangulation', 'Strangulation or choking behaviours - high lethality indicator'),
    ('POST_SEP_ABUSE', 'Post-Separation Abuse', 'Abuse patterns that escalate or continue after relationship ends'),
    ('TECH_MONITORING', 'Technology Monitoring', 'Using technology to track, monitor, or surveil victim'),
    ('FIN_STRANGULATION', 'Financial Strangulation', 'Economic abuse patterns that restrict victim''s financial independence'),
    ('ISOLATION', 'Social Isolation', 'Patterns of isolating victim from family, friends, or support networks'),
    ('FAMILY_COURT_WEAPONISATION', 'Family Court Weaponisation', 'Using family court processes as an abuse vector'),
    ('THREATS_TO_CHILDREN', 'Threats Involving Children', 'Using children as leverage or threatening harm to children'),
    ('STALKING', 'Stalking Behaviour', 'Persistent unwanted contact, following, or surveillance'),
    ('DIGITAL_IMPERSONATION', 'Digital Impersonation', 'Creating fake accounts, impersonating victim online'),
    ('TECH_WEAPONISATION', 'Technology Weaponisation', 'Manipulating smart home devices, IoT, apps to control victim'),
    ('SERVICE_INTERFERENCE', 'Service System Interference', 'Disrupting victim''s access to services, benefits, or support'),
    ('COERCIVE_CONTROL', 'Coercive Control Pattern', 'Overall pattern of coercive and controlling behaviours')
ON CONFLICT (code) DO NOTHING;

-- ============================================================================
-- SEED DATA: Starter Systems
-- ============================================================================
INSERT INTO systems (code, name, category, description) VALUES
    ('PAYID', 'PayID', 'financial', 'Banking PayID system'),
    ('BANK_APP', 'Banking App', 'financial', 'Mobile banking applications'),
    ('FAMILY_COURT', 'Family Court', 'legal', 'Family Court of Australia'),
    ('POLICE', 'Police', 'legal', 'State and federal police services'),
    ('CENTRELINK', 'Centrelink', 'government', 'Services Australia Centrelink'),
    ('MYGOV', 'myGov', 'government', 'Australian Government myGov portal'),
    ('TELCO', 'Telecommunications', 'communications', 'Phone and internet providers'),
    ('SOCIAL_MEDIA', 'Social Media', 'technology', 'Facebook, Instagram, etc.'),
    ('EMAIL', 'Email', 'technology', 'Email services'),
    ('SMART_HOME', 'Smart Home Devices', 'technology', 'IoT, smart speakers, cameras, locks'),
    ('GPS_TRACKING', 'GPS/Location Tracking', 'technology', 'Vehicle trackers, phone location'),
    ('MESSAGING_APP', 'Messaging Apps', 'technology', 'WhatsApp, Signal, Telegram, etc.'),
    ('DATING_APP', 'Dating Apps', 'technology', 'Tinder, Bumble, etc.'),
    ('SCHOOL', 'School System', 'institution', 'Schools and educational institutions'),
    ('HEALTHCARE', 'Healthcare', 'institution', 'Hospitals, GPs, mental health services'),
    ('DFV_SERVICE', 'DFV Service', 'support', 'Domestic and family violence support services')
ON CONFLICT (code) DO NOTHING;
