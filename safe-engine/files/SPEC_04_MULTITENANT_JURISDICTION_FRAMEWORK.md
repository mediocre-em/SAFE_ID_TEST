# SAFE MULTI-TENANT & JURISDICTION FRAMEWORK
**Production-Ready Architecture for Global Deployment**

---

## EXECUTIVE SUMMARY

SAFE will be deployed across multiple contexts:
- **Pilot deployments** (research institutions, service providers)
- **Geographic regions** (Australia, EU, UK, US, Canada)
- **Jurisdictions** (different legal regimes, mandatory reporting rules)
- **Organizational types** (NGOs, banks, government agencies)

This document defines how SAFE:
1. **Isolates tenant data** (strong multi-tenancy)
2. **Adapts to jurisdictions** (configurable legal rules)
3. **Scales deployment** (single codebase, multiple instances)
4. **Maintains constitutional integrity** (universal rules + local adaptation)

**Core Principle**: One constitutional framework, many jurisdictional adaptations.

---

## 1. MULTI-TENANCY ARCHITECTURE

### 1.1 What is a Tenant?

A **tenant** is an independent deployment of SAFE with:
- Isolated data
- Separate user base
- Potentially different configuration
- Own governance structure (within constitutional bounds)

**Examples**:
- `safe_global`: The main SAFE research instance
- `bank_pilot_au`: Australian bank pilot program
- `dvnsw`: Domestic Violence NSW service provider
- `research_oxford`: Oxford University research deployment

### 1.2 Tenant Isolation Levels

**SAFE uses Level 3 (Shared Database, Logical Isolation)**:

| Level | Description | SAFE Usage |
|-------|-------------|------------|
| **Level 1: Separate Instances** | Each tenant gets own server, database | Not used (too expensive) |
| **Level 2: Separate Databases** | Shared server, separate databases | Not used (operational complexity) |
| **Level 3: Shared Database, Logical Isolation** | ✅ Row-level security via `tenant_id` | **SAFE uses this** |
| **Level 4: Shared Everything** | No isolation | Never used (unsafe) |

### 1.3 Implementation

**Every major table has `tenant_id`**:
```sql
-- From DATABASE_SCHEMA_V2_EXECUTABLE.sql

CREATE TABLE signals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    external_id TEXT NOT NULL UNIQUE,
    tenant_id UUID NOT NULL REFERENCES tenants(id),  -- CRITICAL
    ...
);

CREATE TABLE patterns (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),  -- CRITICAL
    ...
);

-- Row-level security enforces isolation
ALTER TABLE signals ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON signals
    USING (tenant_id = current_setting('app.current_tenant')::UUID);

-- Similar for all tenant-specific tables
```

**Application enforces tenant context**:
```python
# File: backend/tenancy/tenant_context.py

class TenantContext:
    """
    Manages tenant context for all operations
    
    Ensures all queries are scoped to current tenant
    """
    
    _current_tenant: Optional[UUID] = None
    
    @classmethod
    def set_tenant(cls, tenant_id: UUID):
        """
        Set current tenant context
        
        All subsequent DB queries will be scoped to this tenant
        """
        cls._current_tenant = tenant_id
        
        # Set PostgreSQL session variable
        db.execute(
            "SET app.current_tenant = %s",
            [str(tenant_id)]
        )
    
    @classmethod
    def get_tenant(cls) -> UUID:
        """Get current tenant ID"""
        if cls._current_tenant is None:
            raise TenantContextError("No tenant context set")
        return cls._current_tenant
    
    @classmethod
    def clear_tenant(cls):
        """Clear tenant context"""
        cls._current_tenant = None
        db.execute("RESET app.current_tenant")

# Usage in API
@app.middleware("http")
async def set_tenant_context(request: Request, call_next):
    """
    Set tenant context from authentication
    """
    # Extract tenant from JWT or API key
    tenant_id = extract_tenant_from_auth(request)
    
    TenantContext.set_tenant(tenant_id)
    
    try:
        response = await call_next(request)
    finally:
        TenantContext.clear_tenant()
    
    return response

# All queries automatically scoped
def get_signals():
    # This query automatically filtered to current tenant via RLS
    return db.query(Signal).all()
```

### 1.4 Tenant Creation

```python
# File: backend/tenancy/tenant_provisioner.py

class TenantProvisioner:
    """
    Provisions new SAFE tenants
    """
    
    def create_tenant(
        self,
        request: TenantCreationRequest
    ) -> Tenant:
        """
        Create new tenant
        
        Steps:
        1. Validate request (governance approval)
        2. Create tenant record
        3. Initialize configuration
        4. Create admin user
        5. Set up audit trail
        """
        # 1. Validate
        self._validate_request(request)
        
        # 2. Create tenant
        tenant = Tenant(
            tenant_code=request.tenant_code,
            name=request.name,
            jurisdiction=request.jurisdiction,
            organization_type=request.org_type,
            jurisdiction_config=self._get_default_config(
                request.jurisdiction
            )
        )
        db.add(tenant)
        db.flush()
        
        # 3. Initialize configuration
        self._initialize_tenant_config(tenant)
        
        # 4. Create admin user
        admin_user = self._create_admin_user(
            tenant=tenant,
            email=request.admin_email
        )
        
        # 5. Audit trail
        self._log_tenant_creation(tenant, request)
        
        db.commit()
        
        return tenant
    
    def _get_default_config(
        self,
        jurisdiction: str
    ) -> Dict[str, Any]:
        """
        Get jurisdiction-specific default configuration
        """
        configs = {
            'AU': {
                'privacy_regime': 'Australian Privacy Act',
                'data_retention_days': 2555,  # 7 years
                'mandatory_reporting': True,
                'mandatory_reporting_types': ['child_abuse'],
                'consent_required': True,
                'risk_geometry_enabled': True,
                'survivor_outputs_default': True
            },
            'EU': {
                'privacy_regime': 'GDPR',
                'data_retention_days': 2555,
                'mandatory_reporting': False,
                'consent_required': True,
                'erasure_enabled': True,
                'risk_geometry_enabled': True,
                'survivor_outputs_default': True
            },
            'US': {
                'privacy_regime': 'State-dependent',
                'data_retention_days': 2555,
                'mandatory_reporting': True,  # Most states
                'mandatory_reporting_types': ['child_abuse'],
                'consent_required': True,
                'risk_geometry_enabled': True,
                'survivor_outputs_default': True
            },
            'GLOBAL': {
                'privacy_regime': 'Strictest applicable',
                'data_retention_days': 2555,
                'mandatory_reporting': False,
                'consent_required': True,
                'erasure_enabled': True,
                'risk_geometry_enabled': True,
                'survivor_outputs_default': True
            }
        }
        
        return configs.get(jurisdiction, configs['GLOBAL'])
```

---

## 2. JURISDICTION-SPECIFIC CONFIGURATION

### 2.1 Configurable Parameters

Different jurisdictions require different rules:

| Parameter | Description | Examples |
|-----------|-------------|----------|
| **Privacy regime** | Which laws apply | GDPR, CCPA, Australian Privacy Act |
| **Data retention** | How long to keep data | 7 years (AU), varies (US) |
| **Mandatory reporting** | Must report certain cases | Child abuse (most), DV (some) |
| **Erasure rights** | Right to be forgotten | Yes (GDPR), Limited (US) |
| **Risk geometry thresholds** | What risk levels trigger action | Varies by jurisdiction |
| **Output restrictions** | What can be shown | Practitioner-only in some jurisdictions |

### 2.2 Jurisdiction Configuration Schema

```python
# File: backend/jurisdiction/jurisdiction_config.py

from pydantic import BaseModel
from typing import List, Optional

class MandatoryReportingRule(BaseModel):
    """
    Defines what must be reported to authorities
    """
    trigger_types: List[str]  # ['child_abuse', 'imminent_danger']
    reporting_threshold: str  # 'SUSPECTED', 'CONFIRMED', 'HIGH_CONFIDENCE'
    reporting_authority: str  # 'Child Protection Services', 'Police'
    reporting_timeline_hours: int  # 24, 48, 72
    exemptions: List[str]  # ['counselor_privilege', 'lawyer_privilege']

class PrivacyRegime(BaseModel):
    """
    Privacy law configuration
    """
    regime_name: str  # 'GDPR', 'CCPA', 'Australian Privacy Act'
    right_to_erasure: bool
    right_to_access: bool
    right_to_portability: bool
    consent_required: bool
    data_minimization_required: bool
    breach_notification_hours: int  # 72 for GDPR

class RiskGeometryConfig(BaseModel):
    """
    Jurisdiction-specific risk configuration
    """
    enabled: bool
    lethality_threshold: str  # 'HIGH', 'MEDIUM', 'LOW'
    requires_practitioner_auth: bool
    max_risk_detail_level: str  # 'FULL', 'SUMMARY', 'NONE'

class JurisdictionConfig(BaseModel):
    """
    Complete jurisdiction configuration
    """
    jurisdiction_code: str  # 'AU', 'EU', 'US-CA'
    jurisdiction_name: str
    privacy_regime: PrivacyRegime
    mandatory_reporting: Optional[MandatoryReportingRule]
    data_retention_days: int
    risk_geometry: RiskGeometryConfig
    
    # Output restrictions
    public_outputs_allowed: bool
    survivor_direct_access: bool
    
    # Legal framework
    legal_basis: str  # 'Research', 'Public interest', 'Consent'
    oversight_body: Optional[str]  # 'Information Commissioner'

# Example configurations
JURISDICTION_CONFIGS = {
    'AU': JurisdictionConfig(
        jurisdiction_code='AU',
        jurisdiction_name='Australia',
        privacy_regime=PrivacyRegime(
            regime_name='Australian Privacy Act 1988',
            right_to_erasure=True,
            right_to_access=True,
            right_to_portability=False,
            consent_required=True,
            data_minimization_required=True,
            breach_notification_hours=72
        ),
        mandatory_reporting=MandatoryReportingRule(
            trigger_types=['child_abuse', 'risk_to_child'],
            reporting_threshold='SUSPECTED',
            reporting_authority='Child Protection Services',
            reporting_timeline_hours=24,
            exemptions=['legal_privilege']
        ),
        data_retention_days=2555,  # 7 years
        risk_geometry=RiskGeometryConfig(
            enabled=True,
            lethality_threshold='MEDIUM',
            requires_practitioner_auth=True,
            max_risk_detail_level='FULL'
        ),
        public_outputs_allowed=True,
        survivor_direct_access=True,
        legal_basis='Research and public interest',
        oversight_body='Office of the Australian Information Commissioner'
    ),
    
    'EU': JurisdictionConfig(
        jurisdiction_code='EU',
        jurisdiction_name='European Union',
        privacy_regime=PrivacyRegime(
            regime_name='GDPR',
            right_to_erasure=True,
            right_to_access=True,
            right_to_portability=True,
            consent_required=True,
            data_minimization_required=True,
            breach_notification_hours=72
        ),
        mandatory_reporting=None,  # Varies by member state
        data_retention_days=2555,
        risk_geometry=RiskGeometryConfig(
            enabled=True,
            lethality_threshold='MEDIUM',
            requires_practitioner_auth=True,
            max_risk_detail_level='FULL'
        ),
        public_outputs_allowed=True,
        survivor_direct_access=True,
        legal_basis='Article 6(1)(e) - Public interest',
        oversight_body='Local Data Protection Authority'
    )
}
```

### 2.3 Applying Jurisdiction Rules

```python
# File: backend/jurisdiction/jurisdiction_handler.py

class JurisdictionHandler:
    """
    Applies jurisdiction-specific rules
    """
    
    def __init__(self, tenant: Tenant):
        self.tenant = tenant
        self.config = JURISDICTION_CONFIGS[tenant.jurisdiction]
    
    def check_mandatory_reporting(
        self,
        signal: Signal,
        classification: Classification
    ) -> Optional[MandatoryReportingAction]:
        """
        Check if signal triggers mandatory reporting
        
        Returns action if reporting required, None otherwise
        """
        if not self.config.mandatory_reporting:
            return None
        
        rule = self.config.mandatory_reporting
        
        # Check if signal matches trigger types
        for trigger in rule.trigger_types:
            if self._matches_trigger(classification, trigger):
                # Check threshold
                if self._meets_threshold(
                    classification,
                    rule.reporting_threshold
                ):
                    return MandatoryReportingAction(
                        trigger_type=trigger,
                        authority=rule.reporting_authority,
                        deadline=datetime.now() + timedelta(
                            hours=rule.reporting_timeline_hours
                        ),
                        legal_basis=self.config.legal_basis
                    )
        
        return None
    
    def enforce_data_retention(
        self,
        entity_age_days: int,
        entity_type: str
    ) -> DataRetentionAction:
        """
        Enforce data retention policy
        """
        max_age = self.config.data_retention_days
        
        if entity_age_days > max_age:
            # Check for legal holds
            if self._has_legal_hold(entity_type):
                return DataRetentionAction(
                    action='RETAIN',
                    reason='Legal hold active',
                    review_date=self._get_legal_hold_review_date()
                )
            
            # Check for mandatory retention
            if self._has_mandatory_retention(entity_type):
                return DataRetentionAction(
                    action='RETAIN',
                    reason='Mandatory reporting retention',
                    review_date=self._get_mandatory_retention_end()
                )
            
            # Otherwise, archive
            return DataRetentionAction(
                action='ARCHIVE',
                reason=f'Exceeded {max_age} day retention',
                archive_date=datetime.now()
            )
        
        return DataRetentionAction(action='RETAIN')
    
    def apply_risk_geometry_restrictions(
        self,
        risk_output: RiskGeometryOutput,
        user_role: str
    ) -> RiskGeometryOutput:
        """
        Apply jurisdiction-specific risk geometry restrictions
        """
        config = self.config.risk_geometry
        
        if not config.enabled:
            # Risk geometry disabled in this jurisdiction
            return RiskGeometryOutput(
                message="Risk analysis not available in this jurisdiction"
            )
        
        if not config.requires_practitioner_auth:
            # Anyone can see risk
            return risk_output
        
        if user_role not in ['practitioner', 'researcher', 'internal']:
            # Not authorized for risk outputs
            return RiskGeometryOutput(
                message="Risk analysis requires professional authorization"
            )
        
        # Apply detail level restriction
        if config.max_risk_detail_level == 'SUMMARY':
            return self._summarize_risk_output(risk_output)
        elif config.max_risk_detail_level == 'NONE':
            return RiskGeometryOutput(
                message="Detailed risk analysis not permitted"
            )
        
        # FULL detail allowed
        return risk_output
```

---

## 3. CROSS-JURISDICTION CHALLENGES

### 3.1 Challenge: Data Transfer

**Problem**: EU tenant wants to analyze signals that reference Australian cases.

**Solution**: Data minimization + jurisdiction tagging

```python
def transfer_signals_between_jurisdictions(
    source_tenant_id: UUID,
    target_tenant_id: UUID,
    signal_ids: List[UUID]
) -> TransferResult:
    """
    Transfer signals between tenants in different jurisdictions
    
    Applies strictest privacy rules
    """
    source_tenant = get_tenant(source_tenant_id)
    target_tenant = get_tenant(target_tenant_id)
    
    # Determine applicable rules
    applicable_rules = determine_applicable_privacy_rules([
        source_tenant.jurisdiction,
        target_tenant.jurisdiction
    ])
    
    # Apply data minimization
    transferred_signals = []
    for signal_id in signal_ids:
        signal = get_signal(signal_id)
        
        # Pseudonymize further if required
        if applicable_rules.requires_full_anonymization:
            signal = anonymize_signal(signal)
        
        # Check consent
        if applicable_rules.requires_explicit_consent:
            if not has_consent_for_transfer(signal):
                continue  # Skip this signal
        
        # Create copy in target tenant
        new_signal = copy_signal_to_tenant(
            signal,
            target_tenant_id
        )
        
        transferred_signals.append(new_signal)
    
    return TransferResult(
        transferred=len(transferred_signals),
        skipped=len(signal_ids) - len(transferred_signals),
        applicable_rules=applicable_rules
    )
```

### 3.2 Challenge: Conflicting Mandatory Reporting

**Problem**: Signal indicates child abuse. AU tenant must report; EU tenant cannot (without consent).

**Solution**: Jurisdiction-aware handling

```python
def handle_cross_jurisdiction_mandatory_reporting(
    signal: Signal,
    classification: Classification
) -> List[MandatoryReportingAction]:
    """
    Handle mandatory reporting across jurisdictions
    """
    actions = []
    
    # Get all tenants that have this signal
    tenants_with_signal = get_tenants_with_signal(signal.id)
    
    for tenant in tenants_with_signal:
        handler = JurisdictionHandler(tenant)
        
        action = handler.check_mandatory_reporting(
            signal,
            classification
        )
        
        if action:
            # This tenant must report
            actions.append({
                'tenant': tenant,
                'action': action,
                'legal_basis': handler.config.legal_basis
            })
    
    # Handle conflicts
    if len(actions) > 1:
        # Multiple jurisdictions with different requirements
        # Document the conflict
        log_jurisdiction_conflict(
            signal=signal,
            actions=actions,
            resolution='Apply most protective for survivor'
        )
    
    return actions
```

---

## 4. TENANT-SPECIFIC CUSTOMIZATION

### 4.1 Customizable vs. Fixed

**FIXED (Constitutional)**: Cannot vary by tenant
- Silo independence
- Anti-harm-hierarchy
- No prediction
- Survivor safety
- Evidence preservation
- Audit immutability

**CONFIGURABLE**: Can vary by tenant
- Risk geometry thresholds
- Output detail levels
- Data retention periods
- Mandatory reporting triggers
- Privacy settings
- Governance structure (within Module 8 bounds)

### 4.2 Tenant Configuration Interface

```python
# File: backend/tenancy/tenant_configurator.py

class TenantConfigurator:
    """
    Manages tenant-specific configuration
    """
    
    def update_tenant_config(
        self,
        tenant_id: UUID,
        config_update: TenantConfigUpdate
    ) -> TenantConfigResult:
        """
        Update tenant configuration
        
        Validates against constitutional constraints
        """
        tenant = get_tenant(tenant_id)
        
        # 1. Validate update doesn't violate constitution
        violations = self._check_constitutional_violations(
            config_update
        )
        
        if violations:
            return TenantConfigResult(
                success=False,
                violations=violations,
                message="Configuration violates constitutional constraints"
            )
        
        # 2. Apply jurisdiction constraints
        jurisdiction_issues = self._check_jurisdiction_compatibility(
            tenant.jurisdiction,
            config_update
        )
        
        if jurisdiction_issues:
            return TenantConfigResult(
                success=False,
                issues=jurisdiction_issues,
                message="Configuration incompatible with jurisdiction"
            )
        
        # 3. Apply update
        tenant.jurisdiction_config.update(config_update.to_dict())
        db.commit()
        
        # 4. Audit
        log_config_change(
            tenant_id=tenant_id,
            changes=config_update,
            performed_by=current_user()
        )
        
        return TenantConfigResult(success=True)
    
    def _check_constitutional_violations(
        self,
        config_update: TenantConfigUpdate
    ) -> List[str]:
        """
        Check if configuration violates constitution
        """
        violations = []
        
        # Example: Cannot disable survivor safety
        if config_update.get('survivor_outputs_default') == False:
            violations.append(
                "Cannot disable survivor-safe outputs (Module 11)"
            )
        
        # Cannot reduce audit retention below minimum
        if config_update.get('audit_retention_days', 0) < 2555:
            violations.append(
                "Audit retention cannot be less than 7 years (Module 1, Article 22)"
            )
        
        # Cannot enable individual prediction
        if config_update.get('enable_individual_prediction'):
            violations.append(
                "Individual prediction prohibited (Module 1, Article 16)"
            )
        
        return violations
```

---

## 5. DEPLOYMENT PATTERNS

### 5.1 Single Tenant (Simple)

**Use case**: Research institution, single organization

```yaml
# config/deployment_single_tenant.yaml
deployment:
  type: single_tenant
  tenant:
    code: safe_research_oxford
    jurisdiction: UK
  
  infrastructure:
    database: single_postgres_instance
    isolation_level: logical
  
  scaling:
    max_signals_per_day: 1000
    max_concurrent_users: 50
```

### 5.2 Multi-Tenant (Production)

**Use case**: SAFE as a service, multiple organizations

```yaml
# config/deployment_multi_tenant.yaml
deployment:
  type: multi_tenant
  
  tenants:
    - code: safe_global
      jurisdiction: GLOBAL
    - code: bank_pilot_au
      jurisdiction: AU
    - code: dvnsw
      jurisdiction: AU
    - code: research_oxford
      jurisdiction: UK
  
  infrastructure:
    database: single_postgres_cluster
    isolation_level: logical_with_rls
    partitioning: by_tenant
  
  scaling:
    max_signals_per_day: 100000
    max_concurrent_users: 1000
    load_balancing: round_robin
```

### 5.3 Federated (Future)

**Use case**: Multiple independent SAFE instances sharing patterns (not signals)

```yaml
# config/deployment_federated.yaml
deployment:
  type: federated
  
  local_instance:
    code: safe_australia
    jurisdiction: AU
  
  federation:
    shares: patterns_only  # Not raw signals
    with:
      - safe_uk
      - safe_canada
    
    synchronization:
      pattern_updates: daily
      ttp_taxonomy: weekly
```

---

## 6. MIGRATION STRATEGY

### 6.1 Migrating From Single to Multi-Tenant

```python
# scripts/migrate_to_multitenant.py

def migrate_to_multitenant(default_tenant_code: str):
    """
    Migrate single-tenant database to multi-tenant
    
    Steps:
    1. Create default tenant
    2. Add tenant_id columns
    3. Populate tenant_id with default tenant
    4. Enable RLS
    5. Validate
    """
    # 1. Create default tenant
    default_tenant = Tenant(
        tenant_code=default_tenant_code,
        name='Default Tenant',
        jurisdiction='GLOBAL'
    )
    db.add(default_tenant)
    db.flush()
    
    # 2. Add tenant_id columns (if not already present)
    tables_to_migrate = [
        'signals',
        'patterns',
        'silo_classifications',
        # ... etc
    ]
    
    for table in tables_to_migrate:
        # Add column
        db.execute(f"""
            ALTER TABLE {table}
            ADD COLUMN IF NOT EXISTS tenant_id UUID
            REFERENCES tenants(id)
        """)
        
        # 3. Populate with default tenant
        db.execute(f"""
            UPDATE {table}
            SET tenant_id = %s
            WHERE tenant_id IS NULL
        """, [default_tenant.id])
        
        # Make NOT NULL
        db.execute(f"""
            ALTER TABLE {table}
            ALTER COLUMN tenant_id SET NOT NULL
        """)
        
        # 4. Enable RLS
        db.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        
        # Create policy
        db.execute(f"""
            CREATE POLICY tenant_isolation ON {table}
            USING (tenant_id = current_setting('app.current_tenant')::UUID)
        """)
    
    db.commit()
    
    # 5. Validate
    validate_tenant_isolation()
```

---

## 7. SUMMARY: PRODUCTION-READY MULTI-TENANCY

**Architecture**:
✅ Row-level security via `tenant_id`
✅ Logical isolation (Level 3)
✅ Application-enforced context
✅ PostgreSQL RLS policies

**Jurisdiction Support**:
✅ Configurable privacy regimes
✅ Mandatory reporting rules
✅ Data retention policies
✅ Risk geometry thresholds
✅ Output restrictions

**Deployment Patterns**:
✅ Single tenant (research)
✅ Multi-tenant (production SaaS)
✅ Federated (future pattern-sharing)

**Constitutional Integrity**:
✅ Core rules FIXED across all tenants
✅ Operational rules CONFIGURABLE within bounds
✅ All config changes audited
✅ Violations blocked at runtime

**This enables SAFE to scale globally while respecting local laws and maintaining constitutional integrity.**
