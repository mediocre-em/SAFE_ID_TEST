# SAFE PRIVACY & ERASURE STRATEGY
**Constitutional AI System - Data Protection & Right to Erasure**

---

## EXECUTIVE SUMMARY

SAFE handles highly sensitive data about domestic violence while operating under strict constitutional constraints. This document defines how SAFE:

1. **Protects PII** through encryption and pseudonymization
2. **Enables right to erasure** without violating audit integrity
3. **Complies with GDPR/privacy laws** across jurisdictions
4. **Maintains constitutional requirements** (immutable audit)
5. **Handles legal conflicts** (subpoenas vs. survivor safety)

**Core Principle**: Erasure means making data unrecoverable while preserving the system's ability to audit its own decisions.

---

## 1. THE PRIVACY ARCHITECTURE

### 1.1 Three-Layer Data Model

```
┌─────────────────────────────────────────────────────────┐
│ LAYER 1: PSEUDONYMIZED DATA (Main Database)            │
│ - No PII stored directly                               │
│ - Only hashes and encrypted blobs                      │
│ - Subject references via subject_id                    │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│ LAYER 2: ENCRYPTION KEYS (Separate Key Store)          │
│ - Per-subject encryption keys                          │
│ - Key destruction = erasure                            │
│ - Master key encrypted, HSM-backed                     │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│ LAYER 3: IMMUTABLE AUDIT (Append-Only Log)             │
│ - Records what happened, not who                       │
│ - Action types, timestamps, decisions                  │
│ - No PII, only pseudonyms                              │
└─────────────────────────────────────────────────────────┘
```

### 1.2 How It Works

**Signal Ingestion**:
```
1. User submits content
2. System detects if content contains PII
3. If PII present:
   a. Generate/retrieve subject_id
   b. Encrypt PII with subject's key
   c. Store encrypted blob in signals.content_encrypted
   d. Hash identifiers for lookup
4. If no PII:
   a. Store directly in signals.original_content
```

**Example**:
```sql
-- User submits: "My name is Jane Smith, case #12345, and he locked me out"

-- Step 1: Detect PII ("Jane Smith", "12345")
-- Step 2: Create subject_key if new
INSERT INTO subject_keys (subject_id) VALUES (gen_random_uuid());

-- Step 3: Encrypt identifiers
INSERT INTO subject_mapping (
    tenant_id,
    subject_id,
    external_identifier_hash, -- hash('jane.smith@example.com')
    encrypted_identifier,     -- encrypt('jane.smith@example.com', subject_key)
    identifier_type
) VALUES (...);

-- Step 4: Store signal with pseudonym
INSERT INTO signals (
    external_id,
    tenant_id,
    subject_id,              -- Link to subject
    content_encrypted,       -- Encrypted: "My name is [REDACTED], case #[REDACTED]..."
    content_hash,
    ingested_at
) VALUES (...);

-- Step 5: Audit log (NO PII)
INSERT INTO audit_log (
    action_type,
    entity_type,
    entity_id,
    user_id,                -- Pseudonymized
    metadata                -- NO identifiers, only: {'action': 'signal_ingested'}
) VALUES (...);
```

---

## 2. RIGHT TO ERASURE (GDPR Article 17)

### 2.1 The Challenge

**Conflict**:
- GDPR: "Right to be forgotten"
- SAFE Constitution: "Immutable audit trail"

**Solution**: Key destruction pseudonymization

### 2.2 Erasure Process

```python
# File: backend/privacy/erasure_handler.py

class ErasureHandler:
    """
    Handles right to erasure requests while preserving audit integrity
    
    Implements: GDPR Article 17 + Module 1 Article 22 (Immutable Audit)
    """
    
    def process_erasure_request(
        self,
        requester_email: str,
        verification_token: str
    ) -> 'ErasureResult':
        """
        Process right to erasure request
        
        Steps:
        1. Verify identity
        2. Locate all associated data
        3. Destroy encryption key
        4. Anonymize audit trail
        5. Document erasure
        """
        # 1. Verify identity
        if not self._verify_identity(requester_email, verification_token):
            raise AuthenticationError("Identity verification failed")
        
        # 2. Find subject
        subject_id = self._find_subject_by_email(requester_email)
        if not subject_id:
            return ErasureResult(
                success=True,
                reason="No data found (already erased or never existed)"
            )
        
        # 3. Check legal holds
        if self._has_active_legal_hold(subject_id):
            return ErasureResult(
                success=False,
                reason="Cannot erase: active legal hold",
                legal_hold_reference=self._get_legal_hold_ref(subject_id)
            )
        
        # 4. Perform erasure
        self._execute_erasure(subject_id)
        
        # 5. Document
        self._log_erasure(subject_id, requester_email)
        
        return ErasureResult(
            success=True,
            erased_at=datetime.now()
        )
    
    def _execute_erasure(self, subject_id: UUID):
        """
        Execute erasure through key destruction
        
        This makes all encrypted data unrecoverable while
        preserving the structure of the audit trail
        """
        # 1. Mark key as erased (DON'T delete row)
        self.db.execute("""
            UPDATE subject_keys
            SET 
                encrypted_key_material = NULL,  -- Destroy the key
                erased_at = NOW()
            WHERE subject_id = %s
        """, [subject_id])
        
        # 2. Anonymize identifier mappings
        self.db.execute("""
            UPDATE subject_mapping
            SET
                external_identifier_hash = encode(
                    digest(random()::text, 'sha256'), 'hex'
                ),  -- Replace with random hash
                encrypted_identifier = NULL  -- Destroy encrypted value
            WHERE subject_id = %s
        """, [subject_id])
        
        # 3. Mark all signals as pseudonymized
        self.db.execute("""
            UPDATE signals
            SET 
                content_encrypted = NULL,  -- Can no longer decrypt
                original_content = '[ERASED per GDPR Article 17]'
            WHERE subject_id = %s
        """, [subject_id])
        
        # 4. Audit trail UNCHANGED
        # The audit_log retains structure:
        # - Action types
        # - Timestamps
        # - Entity IDs (which are pseudonyms)
        # - Constitutional articles
        # But NO PII was ever in audit_log, so nothing to erase
        
        # 5. Legal confirmation
        self.db.execute("""
            INSERT INTO erasure_events (
                subject_id,
                erased_at,
                reason,
                method
            ) VALUES (%s, NOW(), 'GDPR Article 17 request', 'key_destruction')
        """, [subject_id])
```

### 2.3 What Gets Erased vs. Retained

**ERASED** (made unrecoverable):
✅ Name, email, phone, case ID
✅ Signal content containing PII
✅ Any encrypted identifiers
✅ Subject mapping hashes

**RETAINED** (pseudonymized):
✅ Signal structure (timestamps, status, cluster_id)
✅ Silo classifications (HIGH/MEDIUM/LOW confidence)
✅ Pattern memberships
✅ Audit trail (what actions occurred)
✅ Constitutional compliance events

**Example After Erasure**:
```sql
-- BEFORE erasure:
SELECT * FROM signals WHERE id = '...';
-- Returns: content_encrypted, subject_id, timestamps

-- AFTER erasure:
SELECT * FROM signals WHERE id = '...';
-- Returns: 
--   original_content: '[ERASED per GDPR Article 17]'
--   content_encrypted: NULL
--   subject_id: [still links to subject_keys, but key is destroyed]
--   ingested_at: '2025-01-15 10:30:00'  -- Retained
--   status: 'operational'  -- Retained

SELECT * FROM audit_log WHERE entity_id = '...';
-- Still shows:
--   action_type: 'signal_ingested'
--   timestamp: '2025-01-15 10:30:00'
--   constitutional_article: 'Module 4, SG2'
-- But NO identifiers were ever in audit_log
```

---

## 3. JURISDICTION-SPECIFIC COMPLIANCE

### 3.1 Multi-Jurisdiction Support

Different jurisdictions have different privacy requirements:

| Jurisdiction | Requirements | SAFE Implementation |
|--------------|--------------|---------------------|
| **EU (GDPR)** | Right to erasure, data minimization, consent | Key destruction, minimal PII, opt-in |
| **Australia (Privacy Act)** | Right to access, correction, erasure | Same as GDPR |
| **US (varies by state)** | CCPA (California), varying state laws | Configurable per tenant |
| **UK (UK GDPR)** | Similar to EU GDPR | Same as EU |

**Implementation**:
```sql
-- Jurisdiction-specific rules in tenant config
UPDATE tenants SET jurisdiction_config = '{
  "privacy_regime": "GDPR",
  "data_retention_days": 2555,  -- 7 years
  "erasure_enabled": true,
  "consent_required": true,
  "mandatory_reporting": true,
  "reporting_exempts_erasure": true
}'::jsonb
WHERE jurisdiction = 'EU';
```

### 3.2 Mandatory Reporting vs. Erasure Conflict

**Problem**: Some jurisdictions require keeping records of child abuse.

**Solution**: Legal hold mechanism

```python
def handle_erasure_with_mandatory_reporting(
    subject_id: UUID,
    jurisdiction: str
) -> ErasureResult:
    """
    Handle erasure when mandatory reporting rules apply
    """
    # Check if signals contain mandatory reporting triggers
    has_mandatory_report = db.execute("""
        SELECT EXISTS(
            SELECT 1 FROM signals s
            JOIN silo_classifications sc ON s.id = sc.signal_id
            WHERE s.subject_id = %s
            AND sc.metadata @> '{"mandatory_report": true}'
        )
    """, [subject_id]).fetchone()[0]
    
    if has_mandatory_report:
        # Create legal hold
        db.execute("""
            INSERT INTO legal_holds (
                tenant_id,
                hold_type,
                description,
                affects_signals,
                legal_reference,
                initiated_at
            ) VALUES (%s, 'mandatory_reporting', 
                      'Cannot erase: mandatory reporting obligation',
                      true, 
                      'Local child protection laws',
                      NOW())
        """, [tenant_id])
        
        return ErasureResult(
            success=False,
            reason="Erasure blocked by mandatory reporting requirement",
            legal_hold_active=True,
            can_appeal=True
        )
    
    # Otherwise, proceed with erasure
    return execute_erasure(subject_id)
```

---

## 4. SUBPOENA & LEGAL COMPULSION

### 4.1 The Challenge

**Scenario**: Law enforcement subpoenas SAFE data for a case.

**Constitutional Conflict**:
- Module 11 (Survivor Safety): Don't expose survivors to state
- Legal requirement: Must comply with valid court orders

**Solution**: Minimize exposure, document override

### 4.2 Subpoena Response Protocol

```python
class SubpoenaHandler:
    """
    Handles legal compulsion while documenting constitutional overrides
    """
    
    def process_subpoena(
        self,
        subpoena: 'SubpoenaRequest'
    ) -> 'SubpoenaResponse':
        """
        Process subpoena with minimal disclosure principle
        """
        # 1. Validate subpoena
        if not self._validate_legal_authority(subpoena):
            return SubpoenaResponse(
                status='REJECTED',
                reason='Invalid legal authority'
            )
        
        # 2. Document legal hold
        hold_id = self._create_legal_hold(subpoena)
        
        # 3. Determine scope
        scope = self._determine_minimal_scope(subpoena)
        
        # 4. Extract only required data
        data = self._extract_subpoenaed_data(scope)
        
        # 5. Log constitutional override
        self._log_constitutional_override(
            hold_id,
            overridden_articles=['Module 11: Survivor Safety'],
            reason='Valid court order',
            subpoena_reference=subpoena.case_number
        )
        
        # 6. Notify governance council
        self._notify_governance_council(hold_id)
        
        # 7. Return minimal data
        return SubpoenaResponse(
            status='COMPLIED',
            data=data,
            legal_hold_id=hold_id
        )
    
    def _determine_minimal_scope(self, subpoena: 'SubpoenaRequest'):
        """
        Minimize data disclosure to only what's legally required
        """
        # E.g., if subpoena asks for "all data on Jane Doe"
        # and specifies date range 2024-01-01 to 2024-06-30,
        # only return signals from that period, not entire history
        
        return {
            'subject_ids': self._identify_subjects(subpoena.identifiers),
            'date_range': (subpoena.start_date, subpoena.end_date),
            'data_types': subpoena.requested_types,  # 'signals', 'patterns'
            'exclude': ['risk_geometry', 'internal_analysis']
        }
```

### 4.3 Data Provided Under Subpoena

**Minimal Disclosure**:
```
WILL provide:
✅ Signals from specified subject/date range
✅ Signal provenance (where it came from)
✅ Timestamps
✅ Status (operational, contradictory, etc.)

WILL NOT provide:
❌ Risk geometry outputs
❌ Pattern analysis
❌ Other subjects' data
❌ Internal constitutional compliance logs
❌ Governance deliberations
```

**Documentation**:
```sql
INSERT INTO legal_holds (
    tenant_id,
    hold_type,
    description,
    affects_signals,
    legal_reference,
    documentation
) VALUES (
    'tenant_001',
    'subpoena',
    'Court order for signals related to Case #2024-DV-1234',
    true,
    'Superior Court Case #2024-DV-1234',
    '{"court": "Superior Court", "judge": "Hon. Smith", "date_served": "2025-01-15"}'
);
```

---

## 5. BREACH RESPONSE

### 5.1 Breach Scenarios

**Scenario 1**: Database exposed (attacker gets PostgreSQL dump)

**Impact**:
- ✅ Most data is encrypted or pseudonymized
- ✅ Audit trail has no PII
- ⚠️ Encryption keys in subject_keys are encrypted with master key
- ❌ If master key is also compromised, PII can be decrypted

**Mitigation**:
- Master key stored in HSM (Hardware Security Module)
- Key rotation every 90 days
- Immediate key revocation on breach

**Scenario 2**: API compromise (attacker gets API access)

**Impact**:
- ⚠️ Can query pseudonymized data
- ❌ Cannot reverse subject_id to actual identity (no access to subject_mapping)
- ❌ Cannot decrypt encrypted signals (no access to keys)

**Mitigation**:
- Rate limiting
- Query pattern anomaly detection
- Audit all API queries

### 5.2 Breach Notification

```python
def handle_data_breach(
    breach_type: str,
    affected_tables: List[str],
    estimated_records: int
):
    """
    Handle data breach per GDPR Article 33
    """
    # 1. Assess impact
    impact = assess_breach_impact(breach_type, affected_tables)
    
    # 2. Notify regulators (72 hours for GDPR)
    if impact.severity == 'HIGH' and 'EU' in affected_jurisdictions:
        notify_regulator(
            jurisdiction='EU',
            breach_details=impact,
            within_hours=72
        )
    
    # 3. Notify affected subjects
    affected_subject_ids = get_affected_subjects(affected_tables)
    
    for subject_id in affected_subject_ids:
        # Can we notify? Only if we can still decrypt contact info
        if can_contact(subject_id):
            send_breach_notification(subject_id, impact)
    
    # 4. Document in audit
    log_breach(impact, affected_subject_ids)
    
    # 5. Initiate key rotation
    if breach_type == 'key_compromise':
        rotate_all_keys()
```

---

## 6. PRIVACY BY DESIGN CHECKLIST

### 6.1 Development Checklist

**Before deploying any feature:**

- [ ] Does it handle PII? If yes:
  - [ ] Is PII encrypted?
  - [ ] Is encryption key per-subject?
  - [ ] Can data be erased via key destruction?
  
- [ ] Does it write to audit_log? If yes:
  - [ ] Are there NO identifiers in the log?
  - [ ] Only pseudonyms (subject_id, external_id)?
  - [ ] No names, emails, case numbers?

- [ ] Does it expose data via API? If yes:
  - [ ] Only external_id exposed (not internal UUID)?
  - [ ] Rate limiting implemented?
  - [ ] Query patterns monitored?

- [ ] Is it jurisdiction-dependent? If yes:
  - [ ] Configurable per tenant?
  - [ ] Legal hold support?
  - [ ] Mandatory reporting rules respected?

---

## 7. SUMMARY: PRIVACY GUARANTEES

**SAFE guarantees**:

✅ **PII protection**: All PII encrypted, never in plaintext
✅ **Right to erasure**: Key destruction makes data unrecoverable
✅ **Audit integrity**: Immutable audit trail with NO PII
✅ **Minimal exposure**: APIs expose pseudonyms only
✅ **Jurisdiction compliance**: Configurable per region
✅ **Breach resilience**: Master key in HSM, key rotation
✅ **Legal holds**: Can block erasure when legally required
✅ **Subpoena minimization**: Only provide what's legally compelled

**SAFE does NOT**:
❌ Store PII in plaintext anywhere
❌ Delete audit trails (constitutional violation)
❌ Expose internal UUIDs via API
❌ Allow unrestricted data export
❌ Ignore mandatory reporting laws

---

## IMPLEMENTATION TIMELINE

**Month 1-2** (Foundation):
- Implement subject_keys and subject_mapping tables
- Build encryption/decryption infrastructure
- Test key destruction erasure

**Month 3-4** (Legal):
- Implement legal_holds table
- Build subpoena handler
- Test breach response

**Month 5-6** (Compliance):
- Jurisdiction-specific configurations
- GDPR compliance verification
- External privacy audit

**Month 7+** (Ongoing):
- Key rotation automation
- Privacy impact assessments
- Breach drills

---

**This privacy architecture enables SAFE to be both constitutionally compliant AND legally defensible.**
