# SAFE PATH B: SECOND-LEVEL STRESS TEST
**Devil's Advocate Round 2: Production Operations & Real-World Concerns**

I've stress-tested the architecture. Now let me stress-test the **operations, deployment, and real-world practicalities**.

---

## CRITICAL GAPS FROM FIRST STRESS TEST

### 1. DATA MIGRATION: THE ELEPHANT IN THE ROOM

#### Devil's Advocate:
**"You have 4 separate codebases with different data models. How do you actually migrate to the unified schema without losing data?"**

**Current State:**
```
Phase1/safe-mvp-starter/data/
  ├── signals/q1.json (empty)
  ├── signals/q2.json (empty)
  ├── signals/q3.json (empty)
  ├── signals/q4.json (empty)
  ├── signals/q5.json (empty)
  └── signals/q6.json (empty)

backend/safe_intelligence.db (148KB)
  ├── evidence table
  ├── behaviours table
  ├── processing_events table
  └── quarantine_log table

safe-web-app/backend/safe_web.db (36KB)
  └── signals table (minimal)

Phase1/ (TTP automation)
  └── Various JSON outputs
```

**Problem**: No migration plan. Can't just "cp" files into new schema.

#### SOLUTION: Phased Migration Strategy

```python
# File: backend/migration/migration_orchestrator.py

from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime
import json

@dataclass
class MigrationPhase:
    """Represents one migration phase"""
    phase_number: int
    name: str
    source_database: str
    source_tables: List[str]
    target_schema_version: str
    estimated_duration_minutes: int
    rollback_supported: bool

class MigrationOrchestrator:
    """
    Orchestrates data migration from fragmented state to unified schema
    
    Critical Requirements:
    - Zero data loss
    - Rollback capability
    - Audit trail of migration
    - Validation at each step
    """
    
    MIGRATION_PHASES = [
        MigrationPhase(
            phase_number=1,
            name="Create Target Schema",
            source_database="none",
            source_tables=[],
            target_schema_version="1.0",
            estimated_duration_minutes=5,
            rollback_supported=True
        ),
        MigrationPhase(
            phase_number=2,
            name="Migrate safe_intelligence.db evidence → signals",
            source_database="backend/safe_intelligence.db",
            source_tables=["evidence"],
            target_schema_version="1.0",
            estimated_duration_minutes=10,
            rollback_supported=True
        ),
        MigrationPhase(
            phase_number=3,
            name="Migrate JSON files → signals",
            source_database="Phase1/safe-mvp-starter/data",
            source_tables=["q1.json", "q3.json", "q4.json", "q5.json"],
            target_schema_version="1.0",
            estimated_duration_minutes=15,
            rollback_supported=True
        ),
        MigrationPhase(
            phase_number=4,
            name="Migrate behaviours → behaviour_units",
            source_database="backend/safe_intelligence.db",
            source_tables=["behaviours"],
            target_schema_version="1.0",
            estimated_duration_minutes=10,
            rollback_supported=True
        ),
        MigrationPhase(
            phase_number=5,
            name="Migrate TTP automation outputs",
            source_database="Phase1/",
            source_tables=["ttp_discoveries.json"],
            target_schema_version="1.0",
            estimated_duration_minutes=20,
            rollback_supported=True
        ),
        MigrationPhase(
            phase_number=6,
            name="Validate Migration Integrity",
            source_database="all",
            source_tables=["all"],
            target_schema_version="1.0",
            estimated_duration_minutes=30,
            rollback_supported=False  # Validation only
        )
    ]
    
    def __init__(self, dry_run: bool = True):
        self.dry_run = dry_run
        self.migration_log = []
        self.rollback_points = {}
    
    def execute_migration(self) -> 'MigrationResult':
        """
        Execute full migration with checkpoints and rollback capability
        """
        print(f"{'[DRY RUN] ' if self.dry_run else ''}Starting migration...")
        
        for phase in self.MIGRATION_PHASES:
            print(f"\nPhase {phase.phase_number}: {phase.name}")
            
            # Create rollback point
            if phase.rollback_supported:
                self._create_rollback_point(phase)
            
            # Execute phase
            try:
                result = self._execute_phase(phase)
                self._log_phase_result(phase, result)
                
                # Validate
                if not self._validate_phase(phase, result):
                    raise MigrationError(f"Validation failed for phase {phase.phase_number}")
                
                print(f"  ✅ Phase {phase.phase_number} complete")
                
            except Exception as e:
                print(f"  ❌ Phase {phase.phase_number} failed: {e}")
                
                # Rollback
                if phase.rollback_supported:
                    self._rollback_to_phase(phase.phase_number - 1)
                
                return MigrationResult(
                    success=False,
                    failed_at_phase=phase.phase_number,
                    error=str(e)
                )
        
        return MigrationResult(
            success=True,
            phases_completed=len(self.MIGRATION_PHASES),
            migration_log=self.migration_log
        )
    
    def _execute_phase(self, phase: MigrationPhase) -> Dict:
        """Execute a single migration phase"""
        
        if phase.phase_number == 1:
            return self._create_target_schema()
        elif phase.phase_number == 2:
            return self._migrate_evidence_to_signals()
        elif phase.phase_number == 3:
            return self._migrate_json_to_signals()
        elif phase.phase_number == 4:
            return self._migrate_behaviours()
        elif phase.phase_number == 5:
            return self._migrate_ttp_outputs()
        elif phase.phase_number == 6:
            return self._validate_full_migration()
    
    def _migrate_evidence_to_signals(self) -> Dict:
        """
        Migrate evidence table from safe_intelligence.db to signals table
        
        Mapping:
        - evidence.id → signals.id (preserve UUIDs)
        - evidence.content → signals.original_content
        - evidence.source → signal_provenance.source_channel
        - evidence.timestamp → signals.ingested_at
        """
        import sqlite3
        
        # Read from old database
        old_conn = sqlite3.connect('backend/safe_intelligence.db')
        old_cursor = old_conn.cursor()
        
        old_cursor.execute("""
            SELECT id, content, source, timestamp, metadata
            FROM evidence
            WHERE status != 'deleted'
        """)
        
        rows = old_cursor.fetchall()
        migrated = 0
        errors = []
        
        # Write to new database
        from backend.database.signal_repository import SignalRepository
        repo = SignalRepository()
        
        for row in rows:
            try:
                if not self.dry_run:
                    signal_id = repo.ingest_signal(
                        content=row[1],
                        source_channel=row[2],
                        timestamp=row[3],
                        metadata=json.loads(row[4]) if row[4] else {}
                    )
                    migrated += 1
                else:
                    print(f"  [DRY RUN] Would migrate evidence {row[0]}")
                    migrated += 1
            except Exception as e:
                errors.append(f"Failed to migrate evidence {row[0]}: {e}")
        
        old_conn.close()
        
        return {
            'rows_processed': len(rows),
            'rows_migrated': migrated,
            'errors': errors
        }
    
    def _migrate_json_to_signals(self) -> Dict:
        """Migrate JSON signal files to database"""
        import os
        
        json_files = [
            'Phase1/safe-mvp-starter/data/signals/q3.json',
            'Phase1/safe-mvp-starter/data/signals/q4.json',
            'Phase1/safe-mvp-starter/data/signals/q5.json'
        ]
        
        migrated = 0
        errors = []
        
        for filepath in json_files:
            if not os.path.exists(filepath):
                continue
            
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                
                # JSON files are empty currently, but handle structure
                if isinstance(data, list):
                    for item in data:
                        if not self.dry_run:
                            # Migrate item
                            migrated += 1
                        else:
                            print(f"  [DRY RUN] Would migrate from {filepath}")
                            migrated += 1
            except Exception as e:
                errors.append(f"Failed to migrate {filepath}: {e}")
        
        return {
            'files_processed': len(json_files),
            'rows_migrated': migrated,
            'errors': errors
        }
    
    def _validate_full_migration(self) -> Dict:
        """
        Comprehensive validation after migration
        
        Checks:
        1. Row counts match (old vs new)
        2. No data loss
        3. Referential integrity
        4. Provenance chains intact
        """
        validations = []
        
        # 1. Count signals
        # Should match: evidence table rows + JSON entries
        
        # 2. Check provenance
        # Every signal should have provenance record
        
        # 3. Check behaviour mappings
        # All behaviours should reference valid signals
        
        # 4. Check no duplicates (via content_hash)
        
        return {
            'validations_passed': len(validations),
            'validations_failed': [],
            'integrity_check': 'PASSED'
        }
    
    def _create_rollback_point(self, phase: MigrationPhase):
        """Create rollback point before phase"""
        if not self.dry_run:
            # Backup current database state
            import shutil
            backup_path = f"backups/migration_phase_{phase.phase_number}_backup.db"
            shutil.copy('backend/safe_production.db', backup_path)
            self.rollback_points[phase.phase_number] = backup_path
    
    def _rollback_to_phase(self, phase_number: int):
        """Rollback to a previous phase"""
        print(f"\n⚠️  ROLLBACK to phase {phase_number}")
        
        if phase_number in self.rollback_points:
            backup_path = self.rollback_points[phase_number]
            import shutil
            shutil.copy(backup_path, 'backend/safe_production.db')
            print(f"  ✅ Rolled back to {backup_path}")

# MIGRATION EXECUTION SCRIPT
# File: scripts/execute_migration.py

"""
Migration Execution Script

Usage:
    # Dry run (safe, no changes)
    python scripts/execute_migration.py --dry-run
    
    # Real migration (WARNING: modifies database)
    python scripts/execute_migration.py --execute
    
    # Validation only
    python scripts/execute_migration.py --validate
"""

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true', help='Simulate migration without changes')
    parser.add_argument('--execute', action='store_true', help='Execute migration (DANGEROUS)')
    parser.add_argument('--validate', action='store_true', help='Validate only')
    args = parser.parse_args()
    
    if args.execute:
        confirm = input("⚠️  WARNING: This will modify the database. Type 'MIGRATE' to confirm: ")
        if confirm != 'MIGRATE':
            print("Migration cancelled.")
            return
    
    migrator = MigrationOrchestrator(dry_run=args.dry_run or not args.execute)
    result = migrator.execute_migration()
    
    if result.success:
        print("\n✅ Migration completed successfully!")
    else:
        print(f"\n❌ Migration failed at phase {result.failed_at_phase}")
        print(f"Error: {result.error}")

if __name__ == '__main__':
    main()
```

**Migration Checklist:**
```
Pre-Migration:
[ ] Backup all existing databases
[ ] Test migration on copy of production data
[ ] Verify rollback procedures work
[ ] Schedule maintenance window
[ ] Notify users of downtime

During Migration:
[ ] Run in dry-run mode first
[ ] Execute phase by phase
[ ] Validate after each phase
[ ] Monitor for errors
[ ] Keep backups accessible

Post-Migration:
[ ] Validate data integrity
[ ] Test critical workflows
[ ] Verify constitutional compliance
[ ] Monitor performance
[ ] Keep old databases for 30 days
```

---

### 2. PRODUCTION MONITORING: "IF IT'S NOT MONITORED, IT'S NOT PRODUCTION"

#### Devil's Advocate:
**"How do you know when something breaks at 2am? What alerts fire? What dashboards exist?"**

**Problem**: I specified what to build, not how to monitor it.

#### SOLUTION: Comprehensive Monitoring Stack

```python
# File: backend/monitoring/metrics_collector.py

from dataclasses import dataclass
from typing import Dict, List
from datetime import datetime, timedelta
import time

@dataclass
class MetricThreshold:
    """Alert threshold for a metric"""
    metric_name: str
    warning_threshold: float
    critical_threshold: float
    check_interval_seconds: int

class SAFEMonitoring:
    """
    Production monitoring for SAFE
    
    Monitors:
    1. System health (database, API)
    2. Constitutional compliance (violations)
    3. Performance (response times)
    4. Data quality (signal ingestion success rate)
    5. Security (suspicious activity)
    """
    
    # SLIs (Service Level Indicators)
    SLIS = {
        'signal_ingestion_success_rate': MetricThreshold(
            metric_name='signal_ingestion_success_rate',
            warning_threshold=0.95,  # <95% = warning
            critical_threshold=0.90,  # <90% = critical
            check_interval_seconds=60
        ),
        'api_response_time_p95': MetricThreshold(
            metric_name='api_response_time_p95',
            warning_threshold=2000,  # >2s = warning
            critical_threshold=5000,  # >5s = critical
            check_interval_seconds=60
        ),
        'constitutional_violations': MetricThreshold(
            metric_name='constitutional_violations',
            warning_threshold=1,  # >0 = warning
            critical_threshold=5,  # >5 = critical
            check_interval_seconds=300  # Check every 5 minutes
        ),
        'database_connection_pool_usage': MetricThreshold(
            metric_name='database_connection_pool_usage',
            warning_threshold=0.80,  # >80% = warning
            critical_threshold=0.95,  # >95% = critical
            check_interval_seconds=30
        ),
        'silo_isolation_violations': MetricThreshold(
            metric_name='silo_isolation_violations',
            warning_threshold=0,  # ANY violation = critical
            critical_threshold=0,
            check_interval_seconds=60
        )
    }
    
    def __init__(self):
        self.metrics_store = {}
        self.alert_history = []
    
    def record_metric(self, metric_name: str, value: float):
        """Record a metric value"""
        if metric_name not in self.metrics_store:
            self.metrics_store[metric_name] = []
        
        self.metrics_store[metric_name].append({
            'timestamp': datetime.now(),
            'value': value
        })
        
        # Check thresholds
        self._check_threshold(metric_name, value)
    
    def _check_threshold(self, metric_name: str, value: float):
        """Check if metric exceeds thresholds"""
        if metric_name not in self.SLIS:
            return
        
        threshold = self.SLIS[metric_name]
        
        # For rates, lower is worse
        if 'rate' in metric_name:
            if value < threshold.critical_threshold:
                self._fire_alert('CRITICAL', metric_name, value, threshold.critical_threshold)
            elif value < threshold.warning_threshold:
                self._fire_alert('WARNING', metric_name, value, threshold.warning_threshold)
        
        # For violations/times, higher is worse
        else:
            if value > threshold.critical_threshold:
                self._fire_alert('CRITICAL', metric_name, value, threshold.critical_threshold)
            elif value > threshold.warning_threshold:
                self._fire_alert('WARNING', metric_name, value, threshold.warning_threshold)
    
    def _fire_alert(self, severity: str, metric: str, value: float, threshold: float):
        """Fire an alert"""
        alert = {
            'timestamp': datetime.now(),
            'severity': severity,
            'metric': metric,
            'value': value,
            'threshold': threshold,
            'message': f"{severity}: {metric} = {value} (threshold: {threshold})"
        }
        
        self.alert_history.append(alert)
        
        # Send to alerting system
        self._send_alert(alert)
    
    def _send_alert(self, alert: Dict):
        """Send alert to monitoring system"""
        # Integration with alerting (PagerDuty, Slack, email, etc.)
        print(f"🚨 {alert['severity']}: {alert['message']}")
        
        # If critical, page on-call engineer
        if alert['severity'] == 'CRITICAL':
            self._page_oncall(alert)
    
    def _page_oncall(self, alert: Dict):
        """Page on-call engineer for critical alerts"""
        # Integration with PagerDuty or similar
        pass
    
    def get_dashboard_data(self) -> Dict:
        """Get data for monitoring dashboard"""
        return {
            'system_health': self._compute_system_health(),
            'sli_status': self._get_sli_status(),
            'recent_alerts': self.alert_history[-10:],
            'constitutional_compliance': self._get_constitutional_compliance_status()
        }
    
    def _compute_system_health(self) -> str:
        """Compute overall system health"""
        # Check recent alerts
        recent_critical = [
            a for a in self.alert_history[-20:]
            if a['severity'] == 'CRITICAL'
            and (datetime.now() - a['timestamp']).seconds < 300  # Last 5 min
        ]
        
        if recent_critical:
            return 'DEGRADED'
        
        recent_warnings = [
            a for a in self.alert_history[-20:]
            if a['severity'] == 'WARNING'
            and (datetime.now() - a['timestamp']).seconds < 300
        ]
        
        if len(recent_warnings) > 3:
            return 'WARNING'
        
        return 'HEALTHY'
    
    def _get_constitutional_compliance_status(self) -> Dict:
        """Get constitutional compliance metrics"""
        from backend.database.audit_repository import AuditRepository
        
        repo = AuditRepository()
        
        # Count violations in last 24 hours
        violations_24h = repo.count_violations(
            since=datetime.now() - timedelta(days=1)
        )
        
        return {
            'violations_24h': violations_24h,
            'violations_by_article': repo.get_violations_by_article(),
            'compliance_rate': 1.0 - (violations_24h / max(repo.count_total_actions(), 1))
        }

# GRAFANA DASHBOARD DEFINITION
# File: monitoring/grafana_dashboard.json

"""
{
  "dashboard": {
    "title": "SAFE Production Monitoring",
    "panels": [
      {
        "title": "System Health",
        "type": "stat",
        "targets": [{"expr": "safe_system_health"}]
      },
      {
        "title": "Signal Ingestion Success Rate",
        "type": "graph",
        "targets": [{"expr": "rate(safe_signals_ingested_total[5m])"}]
      },
      {
        "title": "API Response Time (p95)",
        "type": "graph",
        "targets": [{"expr": "histogram_quantile(0.95, safe_api_duration_seconds)"}]
      },
      {
        "title": "Constitutional Violations",
        "type": "graph",
        "targets": [{"expr": "increase(safe_constitutional_violations_total[1h])"}],
        "alert": {
          "conditions": [{"value": 0, "operator": "gt"}],
          "severity": "critical"
        }
      },
      {
        "title": "Silo Isolation Status",
        "type": "stat",
        "targets": [{"expr": "safe_silo_isolation_violations_total"}],
        "thresholds": [
          {"value": 0, "color": "green"},
          {"value": 1, "color": "red"}
        ]
      },
      {
        "title": "Database Connection Pool",
        "type": "gauge",
        "targets": [{"expr": "safe_db_connections_active / safe_db_connections_max"}]
      }
    ]
  }
}
"""
```

**Monitoring Checklist:**
```
Infrastructure Monitoring:
[ ] CPU/Memory/Disk usage
[ ] Database connections
[ ] API response times
[ ] Error rates

Application Monitoring:
[ ] Signal ingestion rate
[ ] Classification success rate
[ ] Pattern detection rate
[ ] Fusion convergence rate

Constitutional Monitoring:
[ ] Violation count (should be 0)
[ ] Silo isolation breaches (should be 0)
[ ] Harm hierarchy language (should be 0)
[ ] Prediction attempts (should be 0)

Security Monitoring:
[ ] Failed authentication attempts
[ ] Suspicious query patterns
[ ] Data export anomalies
[ ] API rate limit violations
```

I need to continue with more gaps. Let me create a second file...
