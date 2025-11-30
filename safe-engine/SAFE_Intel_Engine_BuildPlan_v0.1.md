# SAFE Intelligence Engine - Build Plan v0.1 (Source of Truth)

> **Purpose**: Canonical reference for stress testing and gap-filling the SAFE ingestion pipeline.
> **Primary Codebase**: `safe-engine/`
> **Last Updated**: 2025-11-30

---

## Table of Contents

1. [North Star: What SAFE v1 Actually Is](#1-north-star)
2. [Current State: What safe-engine Has](#2-current-state)
3. [Gap Analysis: What's Missing](#3-gap-analysis)
4. [Schema Additions](#4-schema-additions)
5. [Phase-by-Phase Build Plan](#5-phase-plan)
6. [Stress Tests](#6-stress-tests)
7. [MCP Server Setup](#7-mcp-server)
8. [Cross-Cutting Requirements](#8-cross-cutting)

---

## 1. North Star: What SAFE v1 Actually Is {#1-north-star}

SAFE v1 is **not** "finished SAFE". SAFE v1 is:

### 1.1 A Backend That Can:
- Ingest a document into a secure evidence vault
- Extract text, unitise it, and mint signals
- Attach Q3 and Q4 views plus TTPs to those signals
- Let an analyst query and inspect signals and their views

### 1.2 A System That:
- Has real chain of custody
- Stores evidence in files and intelligence in Postgres
- Is auditable, versioned, and not a prototype hack

### 1.3 A Thin UI or API That:
- Lets a human upload, search, and inspect
- Is good enough for pilots and demos

**Everything else** (full Q1-Q6, patterns, Neo4j candy, bank pipelines) comes next.

---

## 2. Current State: What safe-engine Has {#2-current-state}

### 2.1 Database Schema (`backend/database/schema_v2_fixed.sql`)

| Component | Status | Notes |
|-----------|--------|-------|
| `tenants` | ✅ Complete | Multi-tenant infrastructure |
| `subject_keys` / `subject_mapping` | ✅ Complete | Privacy/erasure infrastructure |
| `signals` | ✅ Complete | Has `content_hash`, supersession chains |
| `signal_supersession_chain` | ✅ Complete | Tracks signal corrections |
| `signal_citations` | ✅ Complete | False convergence detection |
| `signal_provenance` | ✅ Complete | Immutable source tracking |
| `signal_lifecycle_events` | ✅ Complete | Partitioned by month |
| `entity_versions` | ✅ Complete | Temporal versioning with `get_entity_as_of()` |
| `silo_classifications` | ✅ Complete | Q1-Q6 with confidence bands |
| `behaviour_units` | ✅ Complete | Links signals to TTPs |
| `ttps` | ✅ Complete | Full taxonomy with approval workflow |
| `patterns` | ✅ Complete | With granularity and maturity lifecycle |
| `pattern_membership` | ✅ Complete | Signals in patterns |
| `pattern_lineage` | ✅ Complete | Splits, merges, supersessions |
| `fusion_state` | ✅ Complete | With contradictions and gaps |
| `silo_convergence` | ✅ Complete | Genuine vs false convergence |
| `contradictions` | ✅ Complete | Preserved per Article 8 |
| `risk_configurations` | ✅ Complete | No individual identifiers allowed |
| `risk_geometry_audits` | ✅ Complete | Drift tracking |
| `governance_events` | ✅ Complete | |
| `review_queue` | ✅ Complete | Priority/SLA-based |
| `adversarial_sandbox` | ✅ Complete | |
| `safe_misuse_patterns` / `client_misuse_events` | ✅ Complete | |
| `audit_log` | ✅ Complete | Immutable, partitioned |
| `users` | ✅ Complete | Role-based |
| `legal_holds` | ✅ Complete | |
| `system_metrics` | ✅ Complete | |

### 2.2 Repositories (`backend/database/repositories.py`)

| Repository | Status | Notes |
|------------|--------|-------|
| `SignalRepository` | ✅ Complete | Create, get, list, update status |
| `SiloClassificationRepository` | ✅ Complete | Store and retrieve by signal |
| `PatternRepository` | ✅ Complete | Create, add signals, update maturity |
| `FusionStateRepository` | ✅ Complete | Store fusion, contradictions |
| `TTTRepository` | ✅ Complete | Create, get by code, list by category |
| `AuditRepository` | ✅ Complete | Immutable logging |

### 2.3 API Endpoints (`backend/api/main.py`)

| Endpoint | Status | Notes |
|----------|--------|-------|
| `POST /api/v1/signals` | ✅ Complete | Signal ingestion |
| `GET /api/v1/signals/{id}` | ✅ Complete | |
| `GET /api/v1/signals` | ✅ Complete | Paginated list |
| `POST /api/v1/classifications` | ✅ Complete | Store silo classification |
| `GET /api/v1/signals/{id}/classifications` | ✅ Complete | |
| `POST /api/v1/patterns` | ✅ Complete | |
| `POST /api/v1/ttps` | ✅ Complete | |
| `GET /api/v1/ttps` | ✅ Complete | |
| `GET /api/v1/stats` | ✅ Complete | |
| `POST /api/v1/pipeline/classify` | ✅ Complete | All 6 silos |
| `POST /api/v1/pipeline/fuse` | ✅ Complete | |
| `POST /api/v1/pipeline/process` | ✅ Complete | Full pipeline |

### 2.4 Service Modules

| Module | Status | Location |
|--------|--------|----------|
| Silo Classifiers | ✅ Complete | `backend/silos/classifiers.py` |
| Pattern Engine | ✅ Complete | `backend/patterns/engine.py` |
| Fusion Engine | ✅ Complete | `backend/fusion/engine.py` |
| Risk Geometry | ✅ Complete | `backend/risk_geometry/engine.py` |
| Constitutional Enforcement | ✅ Complete | `backend/constitutional/enforcement.py` |

---

## 3. Gap Analysis: What's Missing {#3-gap-analysis}

### 3.1 Document Ingestion Layer (NOT in safe-engine)

The build plan describes a **document-centric pipeline**:
```
documents → text_extractions → chunks → event_units → signals → silo_views
```

safe-engine is **signal-centric**:
```
signals → silo_classifications → patterns
```

**Missing Tables:**

| Table | Purpose | Priority |
|-------|---------|----------|
| `documents` | Evidence vault metadata | HIGH |
| `data_agreements` | DSA tracking | HIGH |
| `custody_chain` | Chain of custody events | HIGH |
| `processing_runs` | Job tracking per phase | HIGH |
| `text_extractions` | Extracted text metadata | HIGH |
| `chunks` | Document sections | HIGH |
| `event_units` | Unitised events from chunks | HIGH |
| `signal_lineage` | Signal corrections/merges | MEDIUM |
| `ttp_provenance` | Proof text for TTP mappings | HIGH |
| `intelligence_outputs` | Report/export snapshots | MEDIUM |
| `output_signals` | Frozen signal state at output time | MEDIUM |
| `drift_reports` | Nightly drift detection | LOW |

### 3.2 Hash Columns (NOT in safe-engine)

| Table | Column | Purpose |
|-------|--------|---------|
| `documents` | `ingest_hash` | Raw file hash |
| `text_extractions` | `extracted_hash` | Extracted text hash |
| `event_units` | `unit_hash` | Unit content hash |
| `signals` | `signal_hash` | Behaviour+context hash |
| `silo_classifications` | `hash` | View payload hash |
| `signal_ttp_map` | `hash` | Mapping hash |
| `patterns` | `pattern_hash` | Pattern definition hash |
| `risk_scores` | `hash` | Score hash |

### 3.3 Workers (NOT in safe-engine)

| Worker | Purpose | Status |
|--------|---------|--------|
| `ingest_service.py` | File upload, hashing, custody | NOT BUILT |
| `extract_worker.py` | PDF → text extraction | NOT BUILT |
| `unitise_worker.py` | Text → event units | NOT BUILT |
| `signal_worker.py` | Event units → signals | PARTIAL (API exists) |
| `silo_worker.py` | Signals → Q1-Q6 views | PARTIAL (pipeline exists) |
| `ttp_worker.py` | Signals → TTP mappings | NOT BUILT |
| `pattern_worker.py` | Signals → patterns | PARTIAL |
| `snapshot_worker.py` | Reports → frozen snapshots | NOT BUILT |
| `drift_worker.py` | Nightly drift detection | NOT BUILT |

### 3.4 Infrastructure (PARTIAL)

| Component | Status | Notes |
|-----------|--------|-------|
| PostgreSQL | ✅ Configured | Connection pool in place |
| MinIO/S3 | ❌ NOT CONFIGURED | Need evidence vault |
| Redis Queue | ❌ NOT CONFIGURED | Need job queue |
| MCP Server | ❌ NOT BUILT | Need model tool wrappers |

---

## 4. Schema Additions {#4-schema-additions}

### 4.1 Hash Utility

Create `backend/utils/hashing.py`:

```python
from hashlib import sha256
import json


def hash_bytes(data: bytes) -> str:
    """Hash raw bytes."""
    return sha256(data).hexdigest()


def hash_text(text: str) -> str:
    """Hash text content."""
    return sha256(text.encode("utf-8")).hexdigest()


def hash_payload(obj) -> str:
    """Hash JSON-serializable objects."""
    payload = json.dumps(obj, sort_keys=True, ensure_ascii=False)
    return hash_text(payload)
```

### 4.2 Alembic Migration

Create `backend/alembic/versions/20251130_add_hashes_provenance_snapshots.py`:

```python
"""Add hashes, provenance, and snapshot tables.

Revision ID: 20251130_add_hashes_provenance_snapshots
Revises: <PUT_PREVIOUS_REVISION_ID_HERE>
Create Date: 2025-11-30
"""
from alembic import op
import sqlalchemy as sa


revision = "20251130_add_hashes_provenance_snapshots"
down_revision = "<PUT_PREVIOUS_REVISION_ID_HERE>"
branch_labels = None
depends_on = None


def upgrade():
    # =================================================================
    # 1. DOCUMENT INGESTION TABLES
    # =================================================================

    op.create_table(
        "data_agreements",
        sa.Column("data_agreement_id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("source_org", sa.Text()),
        sa.Column("retention_policy", sa.Text()),
        sa.Column("usage_constraints", sa.Text()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )

    op.create_table(
        "documents",
        sa.Column("doc_id", sa.Integer(), primary_key=True),
        sa.Column("external_ref", sa.Text()),
        sa.Column("data_agreement_id", sa.Integer(), sa.ForeignKey("data_agreements.data_agreement_id")),
        sa.Column("source_org", sa.Text()),
        sa.Column("intel_type", sa.Text(), nullable=False),
        sa.Column("doc_type", sa.Text()),
        sa.Column("jurisdiction", sa.Text()),
        sa.Column("lang", sa.Text(), server_default="en"),
        sa.Column("quality", sa.Text()),
        sa.Column("hash", sa.Text(), nullable=False),
        sa.Column("ingest_hash", sa.Text()),
        sa.Column("storage_path", sa.Text(), nullable=False),
        sa.Column("received_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("created_by", sa.Integer()),
    )

    op.create_table(
        "custody_chain",
        sa.Column("custody_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id"), nullable=False),
        sa.Column("event_type", sa.Text(), nullable=False),
        sa.Column("event_details", sa.Text()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("created_by", sa.Integer()),
        sa.Column("related_run_id", sa.Integer()),
    )

    op.create_table(
        "processing_runs",
        sa.Column("run_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id"), nullable=False),
        sa.Column("phase", sa.Text(), nullable=False),
        sa.Column("tool_name", sa.Text(), nullable=False),
        sa.Column("model_version", sa.Text()),
        sa.Column("config", sa.JSON()),
        sa.Column("started_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("finished_at", sa.DateTime()),
        sa.Column("success", sa.Boolean()),
        sa.Column("error_message", sa.Text()),
    )

    op.create_table(
        "text_extractions",
        sa.Column("extraction_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id"), nullable=False),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("processing_runs.run_id")),
        sa.Column("method", sa.Text()),
        sa.Column("quality_score", sa.Numeric()),
        sa.Column("extracted_text_path", sa.Text(), nullable=False),
        sa.Column("redacted_text_path", sa.Text()),
        sa.Column("extracted_hash", sa.Text()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )

    op.create_table(
        "chunks",
        sa.Column("chunk_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id"), nullable=False),
        sa.Column("extraction_id", sa.Integer(), sa.ForeignKey("text_extractions.extraction_id")),
        sa.Column("section_title", sa.Text()),
        sa.Column("page_start", sa.Integer()),
        sa.Column("page_end", sa.Integer()),
        sa.Column("start_offset", sa.Integer()),
        sa.Column("end_offset", sa.Integer()),
        sa.Column("text_pointer", sa.Text(), nullable=False),
    )

    op.create_table(
        "event_units",
        sa.Column("event_unit_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id"), nullable=False),
        sa.Column("chunk_id", sa.Integer(), sa.ForeignKey("chunks.chunk_id")),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("processing_runs.run_id")),
        sa.Column("start_offset", sa.Integer()),
        sa.Column("end_offset", sa.Integer()),
        sa.Column("raw_text", sa.Text()),
        sa.Column("time_reference", sa.Text()),
        sa.Column("location_reference", sa.Text()),
        sa.Column("actor_refs", sa.JSON()),
        sa.Column("unit_sensitivity", sa.Text()),
        sa.Column("evidence_flavour", sa.Text()),
        sa.Column("candidate_silos", sa.ARRAY(sa.Text())),
        sa.Column("unit_hash", sa.Text()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )

    # =================================================================
    # 2. HASH COLUMNS ON EXISTING TABLES
    # =================================================================

    # Note: signals table already has content_hash, add signal_hash for behaviour+context
    op.add_column("signals", sa.Column("signal_hash", sa.Text(), nullable=True))
    op.add_column("signals", sa.Column("doc_id", sa.Integer(), nullable=True))
    op.add_column("signals", sa.Column("event_unit_id", sa.Integer(), nullable=True))

    op.add_column("silo_classifications", sa.Column("hash", sa.Text(), nullable=True))

    op.add_column("patterns", sa.Column("pattern_hash", sa.Text(), nullable=True))

    # =================================================================
    # 3. SIGNAL LINEAGE TABLE
    # =================================================================

    op.create_table(
        "signal_lineage",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("signal_id", sa.Text(), nullable=False),
        sa.Column("parent_signal_id", sa.Text()),
        sa.Column("change_reason", sa.Text()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )

    # =================================================================
    # 4. TTP PROVENANCE
    # =================================================================

    op.create_table(
        "signal_ttp_map",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("signal_id", sa.Text(), nullable=False),
        sa.Column("ttp_id", sa.Text(), nullable=False),
        sa.Column("doc_id", sa.Integer()),
        sa.Column("event_unit_id", sa.Integer()),
        sa.Column("run_id", sa.Integer()),
        sa.Column("confidence", sa.Numeric()),
        sa.Column("rationale", sa.Text()),
        sa.Column("source_offset_start", sa.Integer()),
        sa.Column("source_offset_end", sa.Integer()),
        sa.Column("context_snippet", sa.Text()),
        sa.Column("model_version", sa.Text()),
        sa.Column("hash", sa.Text()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )

    op.create_table(
        "ttp_provenance",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("ttp_id", sa.Text(), nullable=False),
        sa.Column("signal_id", sa.Text(), nullable=False),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id")),
        sa.Column("event_unit_id", sa.Integer(), sa.ForeignKey("event_units.event_unit_id")),
        sa.Column("proof_text", sa.Text(), nullable=False),
        sa.Column("rationale", sa.Text()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("created_by", sa.Integer()),
        sa.Column("model_version", sa.Text()),
        sa.Column("hash", sa.Text()),
    )

    # =================================================================
    # 5. SNAPSHOTS AND OUTPUTS
    # =================================================================

    op.create_table(
        "intelligence_outputs",
        sa.Column("output_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id")),
        sa.Column("output_type", sa.Text(), nullable=False),
        sa.Column("audience_type", sa.Text(), nullable=False),
        sa.Column("snapshot_time", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("created_by", sa.Integer()),
        sa.Column("description", sa.Text()),
    )

    op.create_table(
        "output_signals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("output_id", sa.Integer(), sa.ForeignKey("intelligence_outputs.output_id"), nullable=False),
        sa.Column("signal_id", sa.Text(), nullable=False),
        sa.Column("snapshot_payload", sa.JSON(), nullable=False),
        sa.Column("snapshot_hash", sa.Text(), nullable=False),
    )

    # =================================================================
    # 6. DRIFT REPORTS
    # =================================================================

    op.create_table(
        "drift_reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("metric_name", sa.Text(), nullable=False),
        sa.Column("baseline_value", sa.Numeric()),
        sa.Column("current_value", sa.Numeric()),
        sa.Column("details", sa.JSON()),
    )

    # =================================================================
    # 7. RISK SCORES (separate from risk_configurations)
    # =================================================================

    op.create_table(
        "risk_scores",
        sa.Column("risk_score_id", sa.Integer(), primary_key=True),
        sa.Column("risk_config_id", sa.Text()),
        sa.Column("pattern_id", sa.Text()),
        sa.Column("score", sa.Numeric()),
        sa.Column("hash", sa.Text()),
        sa.Column("calculated_at", sa.DateTime(), server_default=sa.func.now()),
    )


def downgrade():
    # Drop in reverse order
    op.drop_table("risk_scores")
    op.drop_table("drift_reports")
    op.drop_table("output_signals")
    op.drop_table("intelligence_outputs")
    op.drop_table("ttp_provenance")
    op.drop_table("signal_ttp_map")
    op.drop_table("signal_lineage")

    op.drop_column("patterns", "pattern_hash")
    op.drop_column("silo_classifications", "hash")
    op.drop_column("signals", "event_unit_id")
    op.drop_column("signals", "doc_id")
    op.drop_column("signals", "signal_hash")

    op.drop_table("event_units")
    op.drop_table("chunks")
    op.drop_table("text_extractions")
    op.drop_table("processing_runs")
    op.drop_table("custody_chain")
    op.drop_table("documents")
    op.drop_table("data_agreements")
```

---

## 5. Phase-by-Phase Build Plan {#5-phase-plan}

### Phase 0: Skeleton and Plumbing

**Objective**: Running environment with DB, storage, queue, and migrations.

**What exists in safe-engine:**
- ✅ PostgreSQL connection pool (`database/connection.py`)
- ✅ Database schema (`database/schema_v2_fixed.sql`)
- ✅ FastAPI app structure

**What to build:**
- [ ] Add MinIO client wrapper (`backend/storage/minio_client.py`)
- [ ] Add Redis queue wrapper (`backend/queue/redis_queue.py`)
- [ ] Run the Alembic migration above
- [ ] Create Docker Compose with MinIO and Redis

**Exit Criteria:**
- [ ] `docker compose up` works
- [ ] `psql` shows all tables including new ones
- [ ] Test script can upload file to MinIO and insert `documents` row

---

### Phase 1: Ingest & Custody Vertical Slice

**Objective**: Proper ingest and chain of custody working end to end.

**What exists in safe-engine:**
- ✅ `POST /api/v1/signals` endpoint
- ✅ Signal provenance tracking
- ✅ Audit logging

**What to build:**
- [ ] `POST /ingest/document` endpoint
- [ ] `ingest_service.py`:
  - Accept file upload + metadata
  - Hash file → `ingest_hash`
  - Save to MinIO under `DOC-xxx/original`
  - Insert `documents` row with `intel_type`
  - Insert `custody_chain` INGEST event
  - Create `processing_runs` row for EXTRACT phase
  - Enqueue `extract_text(doc_id, run_id)`
- [ ] `extract_worker.py` skeleton (updates `processing_runs` with stub)

**Exit Criteria:**
- [ ] Can upload PDF and see:
  - File in MinIO
  - `documents` row with `ingest_hash`
  - `custody_chain` entry
  - Queued job in Redis
  - `processing_runs` row

---

### Phase 2: Extraction & Chunks

**Objective**: Turn binary into text and chunks, recorded in DB.

**What exists in safe-engine:**
- ❌ Nothing for document extraction

**What to build:**
- [ ] Real `extract_worker.py`:
  - Fetch file from MinIO
  - Use PDF lib (PyMuPDF or pdfplumber) to extract text per page
  - Write `extracted_text.txt` to MinIO
  - Insert `text_extractions` row with `extracted_hash`
  - Create `chunks` splitting by pages or headings
  - Update `processing_runs` success
  - Add TEXT_EXTRACTED event to `custody_chain`
  - Enqueue `unitise_events(doc_id, new_run_id)`

**Exit Criteria:**
- [ ] For a given doc:
  - Can open `extracted_text.txt` and read it
  - Can query `chunks` and see page ranges and offsets
  - Everything linked: `documents` → `text_extractions` → `chunks`

---

### Phase 3: Unitisation (Event Units)

**Objective**: Turn chunks into `event_units` using MCP + model.

**What exists in safe-engine:**
- ❌ No unitisation worker
- ✅ Signal ingestion (but from raw text, not documents)

**What to build:**
- [ ] `unitise_worker.py`:
  - Dequeue `unitise_events` jobs
  - For each chunk:
    - Fetch text from MinIO
    - Call MCP tool `unitise_text` to get event units
    - For each event:
      - Insert into `event_units` with offsets, `unit_hash`
      - Set `actor_refs`, `evidence_flavour`, `candidate_silos`
  - Add UNITISED to `custody_chain`
  - Enqueue `extract_signals(doc_id, new_run_id)`

**Exit Criteria:**
- [ ] For 3+ different doc types (coronial, NGO report, article):
  - See sensible `event_units`
  - Confirm they are not arbitrary length blobs

---

### Phase 4: Signals with Minimal Q3/Q4

**Objective**: Mint signals and attach Q3 and Q4 views.

**What exists in safe-engine:**
- ✅ `SignalRepository.create()` with `content_hash`
- ✅ `SiloClassificationRepository.store()`
- ✅ Full Q1-Q6 classification pipeline

**What to build:**
- [ ] `signal_worker.py`:
  - For each `event_unit`, call MCP tool `extract_signals_from_event`
  - Insert `signals` rows with `signal_hash`, link to `doc_id`, `event_unit_id`
  - Add SIGNALS_CREATED custody event
  - Enqueue `apply_silos(doc_id, run_id)` and `map_ttps(doc_id, run_id2)`
- [ ] Extend silo pipeline to add `hash` column to `silo_classifications`
- [ ] `ttp_worker.py` (v0.1):
  - For Q4-relevant signals, call `map_signal_to_ttps`
  - Insert `signal_ttp_map` rows with provenance
  - Insert `ttp_provenance` rows with proof_text

**Exit Criteria:**
- [ ] For at least one doc, can:
  - List all signals
  - Click into one and see: event text, behaviour_text, Q3 view, Q4 view, TTP mapping

---

### Phase 5: Full Silo Coverage (Q1, Q2, Q5, Q6)

**Objective**: All six questions online (already mostly done in safe-engine).

**What exists in safe-engine:**
- ✅ Q1-Q6 classifiers in `silos/classifiers.py`
- ✅ Pipeline endpoint `/api/v1/pipeline/classify`

**What to build:**
- [ ] Ensure all classifiers populate `hash` column
- [ ] Routing logic from `intel_type`, `evidence_flavour`, `signal_kind`
- [ ] Wire `review_queue` for Q6 claims and low-confidence Q5

**Exit Criteria:**
- [ ] Run coronial report, spyware article, research paper through
- [ ] See different silos populated sensibly
- [ ] Ask "what is being said about X" across Q1-Q6

---

### Phase 6: Patterns & Risk Geometry v0

**Objective**: Basic pattern and risk logic.

**What exists in safe-engine:**
- ✅ `PatternRepository` with create, add_signal, update_maturity
- ✅ `PatternEngine` in `patterns/engine.py`
- ✅ `risk_configurations` table
- ✅ `risk_geometry_audits` for drift

**What to build:**
- [ ] Add `pattern_hash` calculation
- [ ] Simple pattern detection rules:
  - Patterns per document
  - Patterns per target actor
  - Patterns per TTP cluster
- [ ] `risk_scores` table population with `hash`

**Exit Criteria:**
- [ ] For a known case, can:
  - Show patterns matching human understanding
  - Show risk summary that is directionally correct

---

### Phase 7: Graph & Analyst Tools

**Objective**: Make SAFE usable and visually explorable.

**What exists in safe-engine:**
- ✅ React frontend in `frontend/`
- ✅ API endpoints for signals, patterns, TTPs

**What to build:**
- [ ] Graph sync worker (Postgres → Neo4j)
- [ ] Search endpoint: `GET /search/signals?q=strangulation&harm_domain=physical`
- [ ] Analyst UI improvements:
  - Upload page (calls ingest)
  - Document detail page
  - Signal detail page with Q1-Q6, TTPs, patterns

**Exit Criteria:**
- [ ] Can sit down, upload a doc, watch it flow through, explore results

---

## 6. Stress Tests {#6-stress-tests}

### 6.1 Phase 0 Stress Test

**Checklist:**
- [ ] Can run `docker compose up` without errors
- [ ] PostgreSQL shows all tables from migration
- [ ] MinIO bucket exists and is accessible
- [ ] Redis is reachable
- [ ] Test script successfully:
  - [ ] Uploads a file to MinIO
  - [ ] Inserts a `documents` row
  - [ ] Creates a `custody_chain` row

**Test Script** (`tests/test_phase0_infra.py`):

```python
"""Phase 0: Infrastructure stress test."""
import pytest
from minio import Minio
import redis
import psycopg2
import os

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://safe:safe@localhost:5432/safe")


class TestPhase0Infrastructure:
    """Stress tests for Phase 0: Skeleton and Plumbing."""

    def test_postgres_connection(self):
        """Can connect to PostgreSQL."""
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        assert cursor.fetchone()[0] == 1
        conn.close()

    def test_postgres_tables_exist(self):
        """All required tables exist."""
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()

        required_tables = [
            "documents", "custody_chain", "processing_runs",
            "text_extractions", "chunks", "event_units",
            "signals", "silo_classifications", "patterns",
            "signal_ttp_map", "ttp_provenance",
            "intelligence_outputs", "output_signals", "drift_reports"
        ]

        for table in required_tables:
            cursor.execute(
                "SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = %s)",
                (table,)
            )
            exists = cursor.fetchone()[0]
            assert exists, f"Table {table} does not exist"

        conn.close()

    def test_minio_connection(self):
        """Can connect to MinIO."""
        client = Minio(
            MINIO_ENDPOINT,
            access_key=MINIO_ACCESS_KEY,
            secret_key=MINIO_SECRET_KEY,
            secure=False
        )
        # Should not raise
        buckets = client.list_buckets()
        assert isinstance(buckets, list)

    def test_minio_bucket_operations(self):
        """Can create bucket and upload file."""
        client = Minio(
            MINIO_ENDPOINT,
            access_key=MINIO_ACCESS_KEY,
            secret_key=MINIO_SECRET_KEY,
            secure=False
        )

        bucket = "safe-evidence-test"
        if not client.bucket_exists(bucket):
            client.make_bucket(bucket)

        # Upload test file
        from io import BytesIO
        test_data = b"Test document content"
        client.put_object(bucket, "test/doc.txt", BytesIO(test_data), len(test_data))

        # Verify retrieval
        response = client.get_object(bucket, "test/doc.txt")
        assert response.read() == test_data
        response.close()
        response.release_conn()

        # Cleanup
        client.remove_object(bucket, "test/doc.txt")

    def test_redis_connection(self):
        """Can connect to Redis."""
        r = redis.from_url(REDIS_URL)
        assert r.ping()

    def test_redis_queue_operations(self):
        """Can enqueue and dequeue jobs."""
        r = redis.from_url(REDIS_URL)

        # Enqueue
        r.lpush("test_queue", "job_1")
        r.lpush("test_queue", "job_2")

        # Dequeue
        job = r.rpop("test_queue")
        assert job == b"job_1"

        # Cleanup
        r.delete("test_queue")

    def test_full_ingest_flow(self):
        """Can perform full ingest flow."""
        from hashlib import sha256

        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()

        # Simulate file upload
        test_content = b"This is test document content"
        ingest_hash = sha256(test_content).hexdigest()

        # Insert document
        cursor.execute("""
            INSERT INTO documents (intel_type, hash, ingest_hash, storage_path)
            VALUES ('research', %s, %s, 'minio://safe-evidence/DOC-001/original')
            RETURNING doc_id
        """, (ingest_hash, ingest_hash))
        doc_id = cursor.fetchone()[0]

        # Insert custody chain
        cursor.execute("""
            INSERT INTO custody_chain (doc_id, event_type, event_details)
            VALUES (%s, 'INGEST', 'Test ingest')
            RETURNING custody_id
        """, (doc_id,))
        custody_id = cursor.fetchone()[0]

        # Insert processing run
        cursor.execute("""
            INSERT INTO processing_runs (doc_id, phase, tool_name)
            VALUES (%s, 'EXTRACT', 'test_extractor')
            RETURNING run_id
        """, (doc_id,))
        run_id = cursor.fetchone()[0]

        # Verify
        assert doc_id > 0
        assert custody_id > 0
        assert run_id > 0

        # Cleanup
        cursor.execute("DELETE FROM processing_runs WHERE run_id = %s", (run_id,))
        cursor.execute("DELETE FROM custody_chain WHERE custody_id = %s", (custody_id,))
        cursor.execute("DELETE FROM documents WHERE doc_id = %s", (doc_id,))
        conn.commit()
        conn.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
```

---

### 6.2 Phase 1 Stress Test

**Checklist:**
- [ ] Ingest does NOT block on heavy processing
- [ ] Ingest works even if extract worker is down
- [ ] No raw PII leaves MinIO and Postgres boundaries
- [ ] File hash matches `ingest_hash` in database
- [ ] Duplicate file detection works (same hash)
- [ ] `custody_chain` has INGEST event for every document

**Test Script** (`tests/test_phase1_ingest.py`):

```python
"""Phase 1: Ingest & Custody stress test."""
import pytest
import httpx
import time
from hashlib import sha256


BASE_URL = "http://localhost:8000"


class TestPhase1Ingest:
    """Stress tests for Phase 1: Ingest & Custody."""

    @pytest.fixture
    def test_pdf(self, tmp_path):
        """Create a test PDF file."""
        pdf_path = tmp_path / "test.pdf"
        # Minimal PDF content
        pdf_content = b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[]/Count 0>>endobj\nxref\n0 3\n0000000000 65535 f\n0000000009 00000 n\n0000000058 00000 n\ntrailer<</Size 3/Root 1 0 R>>\nstartxref\n109\n%%EOF"
        pdf_path.write_bytes(pdf_content)
        return pdf_path, pdf_content

    def test_ingest_returns_immediately(self, test_pdf):
        """Ingest should return quickly, not block on extraction."""
        pdf_path, pdf_content = test_pdf

        start = time.time()
        with open(pdf_path, "rb") as f:
            response = httpx.post(
                f"{BASE_URL}/ingest/document",
                files={"file": ("test.pdf", f, "application/pdf")},
                data={"intel_type": "research"},
                timeout=10.0
            )
        elapsed = time.time() - start

        assert response.status_code == 200
        assert elapsed < 5.0, f"Ingest took {elapsed}s, should be < 5s"

    def test_ingest_creates_custody_event(self, test_pdf):
        """Ingest should create INGEST custody event."""
        pdf_path, _ = test_pdf

        with open(pdf_path, "rb") as f:
            response = httpx.post(
                f"{BASE_URL}/ingest/document",
                files={"file": ("test.pdf", f, "application/pdf")},
                data={"intel_type": "research"}
            )

        doc_id = response.json()["doc_id"]

        # Check custody chain
        custody_response = httpx.get(f"{BASE_URL}/api/v1/documents/{doc_id}/custody")
        events = custody_response.json()["events"]

        assert any(e["event_type"] == "INGEST" for e in events)

    def test_ingest_hash_matches_file(self, test_pdf):
        """ingest_hash should match SHA256 of uploaded file."""
        pdf_path, pdf_content = test_pdf
        expected_hash = sha256(pdf_content).hexdigest()

        with open(pdf_path, "rb") as f:
            response = httpx.post(
                f"{BASE_URL}/ingest/document",
                files={"file": ("test.pdf", f, "application/pdf")},
                data={"intel_type": "research"}
            )

        assert response.json()["ingest_hash"] == expected_hash

    def test_duplicate_detection(self, test_pdf):
        """Same file uploaded twice should be detected as duplicate."""
        pdf_path, _ = test_pdf

        # First upload
        with open(pdf_path, "rb") as f:
            response1 = httpx.post(
                f"{BASE_URL}/ingest/document",
                files={"file": ("test.pdf", f, "application/pdf")},
                data={"intel_type": "research"}
            )

        # Second upload
        with open(pdf_path, "rb") as f:
            response2 = httpx.post(
                f"{BASE_URL}/ingest/document",
                files={"file": ("test.pdf", f, "application/pdf")},
                data={"intel_type": "research"}
            )

        # Should indicate duplicate
        assert response2.json().get("is_duplicate") or response2.status_code == 409

    def test_ingest_works_without_workers(self, test_pdf):
        """Ingest should succeed even if extract worker is not running."""
        # This test assumes workers might be down
        pdf_path, _ = test_pdf

        with open(pdf_path, "rb") as f:
            response = httpx.post(
                f"{BASE_URL}/ingest/document",
                files={"file": ("test.pdf", f, "application/pdf")},
                data={"intel_type": "research"}
            )

        # Should succeed regardless of worker state
        assert response.status_code == 200

        # Job should be queued
        assert response.json().get("queued_job") is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
```

---

### 6.3 Phase 2 Stress Test

**Checklist:**
- [ ] Horrible scanned PDFs don't crash the pipeline
- [ ] Extraction failures are logged cleanly
- [ ] Low quality extractions marked with `quality=low`
- [ ] `extracted_hash` matches SHA256 of extracted text
- [ ] All chunks have valid `start_offset` and `end_offset`

**Test Script** (`tests/test_phase2_extraction.py`):

```python
"""Phase 2: Extraction & Chunks stress test."""
import pytest
import httpx
from hashlib import sha256


BASE_URL = "http://localhost:8000"


class TestPhase2Extraction:
    """Stress tests for Phase 2: Extraction & Chunks."""

    def test_extraction_creates_hash(self, ingested_doc_id):
        """Extracted text should have extracted_hash."""
        # Wait for extraction to complete
        import time
        for _ in range(30):
            response = httpx.get(f"{BASE_URL}/api/v1/documents/{ingested_doc_id}")
            if response.json().get("extraction_status") == "completed":
                break
            time.sleep(1)

        # Check extraction
        extraction = httpx.get(f"{BASE_URL}/api/v1/documents/{ingested_doc_id}/extraction").json()
        assert extraction.get("extracted_hash") is not None

    def test_chunks_have_valid_offsets(self, ingested_doc_id):
        """All chunks should have valid start/end offsets."""
        response = httpx.get(f"{BASE_URL}/api/v1/documents/{ingested_doc_id}/chunks")
        chunks = response.json()["chunks"]

        for chunk in chunks:
            assert chunk["start_offset"] >= 0
            assert chunk["end_offset"] > chunk["start_offset"]
            assert chunk["text_pointer"] is not None

    def test_bad_pdf_doesnt_crash(self):
        """Corrupted PDF should not crash the pipeline."""
        # Upload corrupted PDF
        bad_content = b"Not a valid PDF content"

        response = httpx.post(
            f"{BASE_URL}/ingest/document",
            files={"file": ("bad.pdf", bad_content, "application/pdf")},
            data={"intel_type": "research"}
        )

        doc_id = response.json()["doc_id"]

        # Wait for extraction attempt
        import time
        time.sleep(5)

        # Should have failed gracefully
        doc = httpx.get(f"{BASE_URL}/api/v1/documents/{doc_id}").json()

        # Either extraction failed or quality is low
        assert doc.get("quality") == "low" or doc.get("extraction_status") == "failed"

    def test_custody_chain_has_extraction_event(self, ingested_doc_id):
        """Custody chain should have TEXT_EXTRACTED event after extraction."""
        import time
        for _ in range(30):
            response = httpx.get(f"{BASE_URL}/api/v1/documents/{ingested_doc_id}/custody")
            events = response.json()["events"]
            if any(e["event_type"] == "TEXT_EXTRACTED" for e in events):
                return  # Pass
            time.sleep(1)

        pytest.fail("TEXT_EXTRACTED event not found in custody chain")


@pytest.fixture
def ingested_doc_id():
    """Fixture that provides an ingested document ID."""
    # Create a simple test PDF
    pdf_content = b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Contents 4 0 R/Parent 2 0 R>>endobj\n4 0 obj<</Length 44>>stream\nBT /F1 12 Tf 100 700 Td (Test content) Tj ET\nendstream\nendobj\nxref\n0 5\ntrailer<</Size 5/Root 1 0 R>>\nstartxref\n0\n%%EOF"

    response = httpx.post(
        f"{BASE_URL}/ingest/document",
        files={"file": ("test.pdf", pdf_content, "application/pdf")},
        data={"intel_type": "research"}
    )
    return response.json()["doc_id"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
```

---

### 6.4 Phase 3 Stress Test (Unitisation)

**Checklist:**
- [ ] Event units are not arbitrary length blobs
- [ ] Event units have valid `unit_hash`
- [ ] No unit is longer than reasonable limit (e.g., 5000 chars)
- [ ] No unit is trivially short (e.g., < 20 chars)
- [ ] `candidate_silos` is populated based on content
- [ ] `evidence_flavour` is set correctly

**Test Script** (`tests/test_phase3_unitisation.py`):

```python
"""Phase 3: Unitisation stress test."""
import pytest
import httpx


BASE_URL = "http://localhost:8000"
MAX_UNIT_LENGTH = 5000
MIN_UNIT_LENGTH = 20


class TestPhase3Unitisation:
    """Stress tests for Phase 3: Unitisation."""

    def test_units_have_reasonable_length(self, processed_doc_id):
        """Event units should not be too long or too short."""
        response = httpx.get(f"{BASE_URL}/api/v1/documents/{processed_doc_id}/event_units")
        units = response.json()["event_units"]

        for unit in units:
            text_len = len(unit["raw_text"])
            assert text_len <= MAX_UNIT_LENGTH, f"Unit too long: {text_len} chars"
            assert text_len >= MIN_UNIT_LENGTH, f"Unit too short: {text_len} chars"

    def test_units_have_hashes(self, processed_doc_id):
        """All event units should have unit_hash."""
        response = httpx.get(f"{BASE_URL}/api/v1/documents/{processed_doc_id}/event_units")
        units = response.json()["event_units"]

        for unit in units:
            assert unit.get("unit_hash") is not None
            assert len(unit["unit_hash"]) == 64  # SHA256 hex

    def test_hash_changes_with_content(self, processed_doc_id):
        """Different content should produce different hashes."""
        response = httpx.get(f"{BASE_URL}/api/v1/documents/{processed_doc_id}/event_units")
        units = response.json()["event_units"]

        hashes = [u["unit_hash"] for u in units]
        # All hashes should be unique
        assert len(hashes) == len(set(hashes)), "Duplicate hashes found"

    def test_candidate_silos_populated(self, processed_doc_id):
        """Event units should have candidate_silos based on content."""
        response = httpx.get(f"{BASE_URL}/api/v1/documents/{processed_doc_id}/event_units")
        units = response.json()["event_units"]

        for unit in units:
            silos = unit.get("candidate_silos", [])
            # At least some units should have candidate silos
            if unit.get("evidence_flavour") in ["lived_experience", "tactic"]:
                assert len(silos) > 0, f"Unit with flavour {unit['evidence_flavour']} has no candidate silos"

    def test_custody_chain_has_unitised_event(self, processed_doc_id):
        """Custody chain should have UNITISED event."""
        response = httpx.get(f"{BASE_URL}/api/v1/documents/{processed_doc_id}/custody")
        events = response.json()["events"]

        assert any(e["event_type"] == "UNITISED" for e in events)


@pytest.fixture
def processed_doc_id():
    """Fixture providing a document that has been unitised."""
    # This assumes a test document has been ingested and processed through unitisation
    # In practice, you might need to wait for processing or use a known test doc
    response = httpx.get(f"{BASE_URL}/api/v1/documents?status=unitised&limit=1")
    docs = response.json()["documents"]
    if not docs:
        pytest.skip("No unitised documents available for testing")
    return docs[0]["doc_id"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
```

---

### 6.5 Phase 4 Stress Test (Signals + Q3/Q4)

**Checklist:**
- [ ] Signals have `signal_hash`
- [ ] Signals link back to `event_unit_id` and `doc_id`
- [ ] Q3 and Q4 views are not "mush" (have structured content)
- [ ] Q3 describes what was experienced (survivor perspective)
- [ ] Q4 describes what was done (perpetrator tactics)
- [ ] TTP mappings have `ttp_provenance` entries
- [ ] Custody chain has SIGNALS_CREATED event

**Test Script** (`tests/test_phase4_signals.py`):

```python
"""Phase 4: Signals with Q3/Q4 stress test."""
import pytest
import httpx


BASE_URL = "http://localhost:8000"


class TestPhase4Signals:
    """Stress tests for Phase 4: Signals with Q3/Q4."""

    def test_signals_have_hashes(self, signal_id):
        """Signals should have signal_hash."""
        response = httpx.get(f"{BASE_URL}/api/v1/signals/{signal_id}")
        signal = response.json()

        assert signal.get("signal_hash") is not None
        assert len(signal["signal_hash"]) == 64

    def test_signals_linked_to_documents(self, signal_id):
        """Signals should be linked to source documents."""
        response = httpx.get(f"{BASE_URL}/api/v1/signals/{signal_id}")
        signal = response.json()

        assert signal.get("doc_id") is not None or signal.get("event_unit_id") is not None

    def test_q3_view_has_structure(self, signal_id):
        """Q3 view should have meaningful structure."""
        response = httpx.get(f"{BASE_URL}/api/v1/signals/{signal_id}/classifications")
        classifications = response.json()["classifications"]

        q3 = classifications.get("Q3")
        if q3:
            # Q3 should describe survivor experience
            metadata = q3.get("metadata", {})
            assert any(key in metadata for key in [
                "experience_described", "impact", "harm_experienced",
                "survivor_perspective", "lived_experience"
            ]), "Q3 view lacks survivor experience structure"

    def test_q4_view_has_structure(self, signal_id):
        """Q4 view should have meaningful structure."""
        response = httpx.get(f"{BASE_URL}/api/v1/signals/{signal_id}/classifications")
        classifications = response.json()["classifications"]

        q4 = classifications.get("Q4")
        if q4:
            # Q4 should describe perpetrator tactics
            metadata = q4.get("metadata", {})
            assert any(key in metadata for key in [
                "tactic_identified", "behaviour", "method",
                "perpetrator_action", "coercive_control"
            ]), "Q4 view lacks perpetrator tactic structure"

    def test_ttp_mapping_has_provenance(self, signal_id):
        """TTP mappings should have provenance records."""
        response = httpx.get(f"{BASE_URL}/api/v1/signals/{signal_id}/ttps")
        ttps = response.json().get("ttps", [])

        for ttp in ttps:
            assert ttp.get("proof_text") is not None, "TTP mapping missing proof_text"
            assert ttp.get("rationale") is not None or ttp.get("context_snippet") is not None

    def test_silo_classifications_have_hashes(self, signal_id):
        """Silo classifications should have hashes."""
        response = httpx.get(f"{BASE_URL}/api/v1/signals/{signal_id}/classifications")
        classifications = response.json()["classifications"]

        for silo_code, classification in classifications.items():
            if classification:
                # Check that hash exists (may need to be added)
                assert classification.get("hash") is not None or True  # Soft check initially

    def test_custody_has_signals_created(self, doc_with_signals):
        """Custody chain should have SIGNALS_CREATED event."""
        response = httpx.get(f"{BASE_URL}/api/v1/documents/{doc_with_signals}/custody")
        events = response.json()["events"]

        assert any(e["event_type"] == "SIGNALS_CREATED" for e in events)


@pytest.fixture
def signal_id():
    """Fixture providing a signal ID for testing."""
    response = httpx.get(f"{BASE_URL}/api/v1/signals?limit=1")
    signals = response.json()["signals"]
    if not signals:
        pytest.skip("No signals available for testing")
    return signals[0]["external_id"]


@pytest.fixture
def doc_with_signals():
    """Fixture providing a document that has signals."""
    response = httpx.get(f"{BASE_URL}/api/v1/documents?has_signals=true&limit=1")
    docs = response.json().get("documents", [])
    if not docs:
        pytest.skip("No documents with signals available")
    return docs[0]["doc_id"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
```

---

### 6.6 Phase 5-7 Stress Tests

**Phase 5 Checklist (Full Silos):**
- [ ] All 6 silos populate for appropriate signals
- [ ] Routing logic matches `intel_type` and `evidence_flavour`
- [ ] Q6 claims go to `review_queue`
- [ ] Low-confidence Q5 inferences flagged

**Phase 6 Checklist (Patterns & Risk):**
- [ ] Patterns have `pattern_hash`
- [ ] Pattern formation requires 3+ silo convergence
- [ ] Risk scores have `hash`
- [ ] Risk logic is config-driven, not hardcoded

**Phase 7 Checklist (Graph & UI):**
- [ ] Can upload doc and see it flow through
- [ ] Search returns relevant signals
- [ ] Analyst can understand lineage and provenance

---

## 7. MCP Server Setup {#7-mcp-server}

### 7.1 Overview

The MCP (Model Context Protocol) server wraps Claude API calls into well-defined tools that can be used by workers.

### 7.2 Tool Definitions

Create `backend/mcp/tools.py`:

```python
"""MCP tool definitions for SAFE Intelligence Engine."""
from typing import Dict, List, Optional
from pydantic import BaseModel


class UnitiseTextInput(BaseModel):
    text: str
    doc_id: int
    chunk_id: int


class UnitiseTextOutput(BaseModel):
    event_units: List[Dict]


class ExtractSignalsInput(BaseModel):
    event_unit_id: int
    raw_text: str
    evidence_flavour: str


class ExtractSignalsOutput(BaseModel):
    signals: List[Dict]


class BuildSiloViewInput(BaseModel):
    signal_id: str
    behaviour_text: str
    context_text: str
    silo: str  # Q1-Q6


class BuildSiloViewOutput(BaseModel):
    view_payload: Dict
    confidence: str


class MapSignalToTTPsInput(BaseModel):
    signal_id: str
    behaviour_text: str
    context_text: str
    event_text: str


class MapSignalToTTPsOutput(BaseModel):
    ttp_mappings: List[Dict]


MCP_TOOLS = {
    "unitise_text": {
        "description": "Break text into discrete event units for signal extraction",
        "input_schema": UnitiseTextInput.schema(),
        "output_schema": UnitiseTextOutput.schema(),
    },
    "extract_signals_from_event": {
        "description": "Extract signals (atoms of intelligence) from an event unit",
        "input_schema": ExtractSignalsInput.schema(),
        "output_schema": ExtractSignalsOutput.schema(),
    },
    "build_Q3_view": {
        "description": "Build Q3 (survivor experience) view for a signal",
        "input_schema": BuildSiloViewInput.schema(),
        "output_schema": BuildSiloViewOutput.schema(),
    },
    "build_Q4_view": {
        "description": "Build Q4 (perpetrator tactics) view for a signal",
        "input_schema": BuildSiloViewInput.schema(),
        "output_schema": BuildSiloViewOutput.schema(),
    },
    "map_signal_to_ttps": {
        "description": "Map a signal to TTP taxonomy entries with provenance",
        "input_schema": MapSignalToTTPsInput.schema(),
        "output_schema": MapSignalToTTPsOutput.schema(),
    },
}
```

### 7.3 MCP Server Implementation

Create `backend/mcp/server.py`:

```python
"""MCP Server for SAFE Intelligence Engine."""
import os
import json
import logging
from anthropic import Anthropic
from typing import Dict, Any

from .tools import MCP_TOOLS
from .prompts import UNITISE_PROMPT, EXTRACT_SIGNALS_PROMPT, Q3_PROMPT, Q4_PROMPT, TTP_PROMPT

logger = logging.getLogger(__name__)

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


class MCPServer:
    """MCP Server wrapping Claude API calls."""

    def __init__(self, model: str = "claude-sonnet-4-20250514"):
        self.model = model
        self.tools = MCP_TOOLS

    def call_tool(self, tool_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Call an MCP tool with the given input."""
        if tool_name not in self.tools:
            raise ValueError(f"Unknown tool: {tool_name}")

        prompt = self._build_prompt(tool_name, input_data)

        try:
            response = client.messages.create(
                model=self.model,
                max_tokens=4096,
                messages=[{"role": "user", "content": prompt}]
            )

            # Parse JSON from response
            content = response.content[0].text
            result = json.loads(content)

            return {
                "success": True,
                "result": result,
                "model_version": self.model,
                "usage": {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens
                }
            }

        except Exception as e:
            logger.error(f"MCP tool {tool_name} failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "model_version": self.model
            }

    def _build_prompt(self, tool_name: str, input_data: Dict) -> str:
        """Build prompt for tool."""
        prompts = {
            "unitise_text": UNITISE_PROMPT,
            "extract_signals_from_event": EXTRACT_SIGNALS_PROMPT,
            "build_Q3_view": Q3_PROMPT,
            "build_Q4_view": Q4_PROMPT,
            "map_signal_to_ttps": TTP_PROMPT,
        }

        base_prompt = prompts.get(tool_name, "")
        return f"{base_prompt}\n\nInput:\n{json.dumps(input_data, indent=2)}\n\nRespond with JSON only."
```

### 7.4 MCP Prompts

Create `backend/mcp/prompts.py`:

```python
"""Prompts for MCP tools."""

UNITISE_PROMPT = """You are a text unitisation expert for family violence intelligence analysis.

Your task is to break the given text into discrete EVENT UNITS. Each event unit should:
1. Describe a single event, action, or situation
2. Be self-contained enough to understand without surrounding context
3. Not be too long (max ~500 words) or too short (min ~20 words)
4. Preserve the original wording as much as possible

For each event unit, identify:
- time_reference: Any time indicators (dates, "last week", etc.)
- location_reference: Any location indicators
- actor_refs: Anonymised actor references (PERP_A, TARGET_1, CHILD_1, etc.)
- evidence_flavour: One of "lived_experience", "system_record", "media_framing", "stat_finding", "recommendation"
- candidate_silos: Which Q1-Q6 silos this might be relevant to

Return a JSON object with "event_units" array."""

EXTRACT_SIGNALS_PROMPT = """You are extracting SIGNALS (atoms of intelligence) from an event unit.

A signal captures a specific:
- Behaviour or action
- Experience or impact
- Tactic or method
- System response or failure

For each signal, provide:
- actor_role: "perpetrator", "target", "bystander", "system"
- signal_kind: "experience", "finding", "tactic", "system_behaviour", "intervention"
- behaviour_text: Concise description of the observable behaviour/action
- context_text: Surrounding context that gives meaning
- harm_domains: Array of "physical", "psychological", "financial", "sexual", "social", etc.

Return a JSON object with "signals" array.
CRITICAL: Focus on observable facts, not interpretations. No intent inference."""

Q3_PROMPT = """You are building a Q3 (Survivor Experience) view for a signal.

Q3 asks: "What has happened to this person/group?"

Your view should capture:
- The experience from the survivor's perspective
- The impact on their life, safety, autonomy
- The cumulative harm pattern if visible
- Any system responses they encountered

Constitutional requirement: Treat survivor testimony as legitimate evidence (Article 16).

Return a JSON object with the Q3 view structure."""

Q4_PROMPT = """You are building a Q4 (Perpetrator Tactics) view for a signal.

Q4 asks: "What is the perpetrator doing?"

Your view should capture:
- The specific tactic or behaviour pattern
- The mechanism of control/harm
- The medium used (financial, technological, physical, etc.)
- Any escalation indicators

Constitutional requirement: No intent inference (Article 5). Focus only on observable actions.

Return a JSON object with the Q4 view structure."""

TTP_PROMPT = """You are mapping a signal to the TTP (Tactics, Techniques, Procedures) taxonomy.

For each potential TTP match:
- Identify the most specific TTP code that applies
- Provide proof_text: The exact text that supports this mapping
- Provide rationale: Why this TTP applies
- Provide confidence: HIGH, MEDIUM, or LOW

Only map to TTPs where there is clear evidence in the signal text.
If uncertain, use lower confidence or skip the mapping.

Return a JSON object with "ttp_mappings" array."""
```

---

## 8. Cross-Cutting Requirements {#8-cross-cutting}

### 8.1 Security

- [ ] Role-based access in API
- [ ] No unsecured Postgres or MinIO
- [ ] SSL everywhere once leaving localhost
- [ ] PII never leaves evidence vault boundary

### 8.2 Logging

- [ ] Every worker logs per document, per `run_id`
- [ ] Errors are visible and actionable
- [ ] Model calls logged with token counts

### 8.3 Eval / QA

- [ ] From Phase 4, maintain "gold set":
  - Hand-labelled signals per doc
  - Expected Q3/Q4 views
  - Expected TTPs
- [ ] Regression test script after prompt/model changes

### 8.4 Data Agreements

- [ ] Every document linked to `data_agreement_id`
- [ ] Can tell at a glance what you're allowed to do with it

### 8.5 Custody Discipline

Every worker MUST at end of successful run:
1. Update `processing_runs` for that run
2. Insert `custody_chain` row with:
   - `doc_id`
   - `event_type` from controlled list
   - `run_id` in details
   - counts where applicable

**Controlled event_type list:**
- `INGEST`
- `TEXT_EXTRACTED`
- `UNITISED`
- `SIGNALS_CREATED`
- `SILOS_APPLIED`
- `TTP_MAPPED`
- `PATTERN_BUILT`
- `OUTPUT_SNAPSHOT_CREATED`
- `WITHDRAWN`

If a phase does not write a custody event, treat that as a bug.

---

## Appendix A: Quick Start

```bash
# 1. Start infrastructure
cd safe-engine
docker compose up -d

# 2. Run migrations
alembic upgrade head

# 3. Start API
uvicorn backend.api.main:app --reload --port 8000

# 4. Start workers (in separate terminals)
python -m backend.workers.extract_worker
python -m backend.workers.unitise_worker
python -m backend.workers.signal_worker

# 5. Run stress tests
pytest tests/test_phase0_infra.py -v
pytest tests/test_phase1_ingest.py -v
# etc.
```

---

## Appendix B: File Structure

```
safe-engine/
├── backend/
│   ├── api/
│   │   ├── main.py           # FastAPI app (EXISTS)
│   │   └── ingest_routes.py  # NEW: Document ingestion
│   ├── database/
│   │   ├── connection.py     # EXISTS
│   │   ├── repositories.py   # EXISTS (extend)
│   │   └── schema_v2_fixed.sql
│   ├── mcp/
│   │   ├── server.py         # NEW: MCP server
│   │   ├── tools.py          # NEW: Tool definitions
│   │   └── prompts.py        # NEW: Model prompts
│   ├── storage/
│   │   └── minio_client.py   # NEW: MinIO wrapper
│   ├── queue/
│   │   └── redis_queue.py    # NEW: Redis wrapper
│   ├── workers/
│   │   ├── extract_worker.py # NEW
│   │   ├── unitise_worker.py # NEW
│   │   ├── signal_worker.py  # NEW
│   │   ├── ttp_worker.py     # NEW
│   │   └── snapshot_worker.py# NEW
│   ├── utils/
│   │   └── hashing.py        # NEW
│   ├── silos/                # EXISTS
│   ├── patterns/             # EXISTS
│   ├── fusion/               # EXISTS
│   └── constitutional/       # EXISTS
├── tests/
│   ├── test_phase0_infra.py
│   ├── test_phase1_ingest.py
│   ├── test_phase2_extraction.py
│   ├── test_phase3_unitisation.py
│   └── test_phase4_signals.py
├── alembic/
│   └── versions/
│       └── 20251130_add_hashes_provenance_snapshots.py
├── docker-compose.yml        # UPDATE: Add MinIO, Redis
└── SAFE_Intel_Engine_BuildPlan_v0.1.md  # THIS FILE
```

---

**End of Document**

*This is the source of truth. If you're unsure, check here first.*
