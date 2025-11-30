"""Add document ingestion pipeline tables, hashes, provenance, and snapshots.

Revision ID: 20251130_001
Revises: None (initial migration for new tables)
Create Date: 2025-11-30

This migration adds:
1. Document ingestion tables (documents, custody_chain, processing_runs, etc.)
2. Hash columns on existing tables for tamper detection
3. TTP provenance tracking
4. Snapshot/output tables for reproducibility
5. Drift detection
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20251130_001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # =================================================================
    # 1. DATA AGREEMENTS (DSA tracking)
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

    # =================================================================
    # 2. DOCUMENTS (Evidence metadata)
    # =================================================================
    op.create_table(
        "documents",
        sa.Column("doc_id", sa.Integer(), primary_key=True),
        sa.Column("external_ref", sa.Text()),
        sa.Column("data_agreement_id", sa.Integer(), sa.ForeignKey("data_agreements.data_agreement_id")),
        sa.Column("source_org", sa.Text()),
        sa.Column("intel_type", sa.Text(), nullable=False),  # research, social, threat, technology
        sa.Column("doc_type", sa.Text()),  # coronial_report, court_judgement, etc
        sa.Column("jurisdiction", sa.Text()),
        sa.Column("lang", sa.Text(), server_default="en"),
        sa.Column("quality", sa.Text()),  # high, medium, low
        sa.Column("hash", sa.Text(), nullable=False),  # Content hash
        sa.Column("ingest_hash", sa.Text()),  # Raw file hash at ingest
        sa.Column("storage_path", sa.Text(), nullable=False),  # MinIO path
        sa.Column("received_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("created_by", sa.Integer()),
    )
    op.create_index("idx_documents_hash", "documents", ["hash"])
    op.create_index("idx_documents_intel_type", "documents", ["intel_type"])

    # =================================================================
    # 3. CUSTODY CHAIN (Chain of custody events)
    # =================================================================
    op.create_table(
        "custody_chain",
        sa.Column("custody_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id", ondelete="CASCADE"), nullable=False),
        sa.Column("event_type", sa.Text(), nullable=False),  # INGEST, TEXT_EXTRACTED, UNITISED, etc
        sa.Column("event_details", sa.Text()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("created_by", sa.Integer()),
        sa.Column("related_run_id", sa.Integer()),
    )
    op.create_index("idx_custody_doc", "custody_chain", ["doc_id"])
    op.create_index("idx_custody_event_type", "custody_chain", ["event_type"])

    # =================================================================
    # 4. PROCESSING RUNS (Job tracking per phase)
    # =================================================================
    op.create_table(
        "processing_runs",
        sa.Column("run_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id", ondelete="CASCADE"), nullable=False),
        sa.Column("phase", sa.Text(), nullable=False),  # EXTRACT, UNITISE, SIGNALS, SILOS, TTP_MAP
        sa.Column("tool_name", sa.Text(), nullable=False),
        sa.Column("model_version", sa.Text()),
        sa.Column("config", sa.JSON()),
        sa.Column("started_at", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("finished_at", sa.DateTime()),
        sa.Column("success", sa.Boolean()),
        sa.Column("error_message", sa.Text()),
    )
    op.create_index("idx_processing_doc", "processing_runs", ["doc_id"])
    op.create_index("idx_processing_phase", "processing_runs", ["phase"])

    # =================================================================
    # 5. TEXT EXTRACTIONS
    # =================================================================
    op.create_table(
        "text_extractions",
        sa.Column("extraction_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id", ondelete="CASCADE"), nullable=False),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("processing_runs.run_id")),
        sa.Column("method", sa.Text()),  # pdf_text, ocr
        sa.Column("quality_score", sa.Numeric()),
        sa.Column("extracted_text_path", sa.Text(), nullable=False),  # MinIO path
        sa.Column("redacted_text_path", sa.Text()),
        sa.Column("extracted_hash", sa.Text()),  # Hash of extracted text
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )
    op.create_index("idx_extractions_doc", "text_extractions", ["doc_id"])

    # =================================================================
    # 6. CHUNKS (Document sections)
    # =================================================================
    op.create_table(
        "chunks",
        sa.Column("chunk_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id", ondelete="CASCADE"), nullable=False),
        sa.Column("extraction_id", sa.Integer(), sa.ForeignKey("text_extractions.extraction_id")),
        sa.Column("section_title", sa.Text()),
        sa.Column("page_start", sa.Integer()),
        sa.Column("page_end", sa.Integer()),
        sa.Column("start_offset", sa.Integer()),  # Char offset in full text
        sa.Column("end_offset", sa.Integer()),
        sa.Column("text_pointer", sa.Text(), nullable=False),  # Path/key to text blob
    )
    op.create_index("idx_chunks_doc", "chunks", ["doc_id"])
    op.create_index("idx_chunks_extraction", "chunks", ["extraction_id"])

    # =================================================================
    # 7. EVENT UNITS (Unitised events from chunks)
    # =================================================================
    op.create_table(
        "event_units",
        sa.Column("event_unit_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id", ondelete="CASCADE"), nullable=False),
        sa.Column("chunk_id", sa.Integer(), sa.ForeignKey("chunks.chunk_id")),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("processing_runs.run_id")),
        sa.Column("start_offset", sa.Integer()),  # Within full text
        sa.Column("end_offset", sa.Integer()),
        sa.Column("raw_text", sa.Text()),  # Redacted working copy
        sa.Column("time_reference", sa.Text()),
        sa.Column("location_reference", sa.Text()),
        sa.Column("actor_refs", sa.JSON()),  # ["PERP_A", "TARGET_1"]
        sa.Column("unit_sensitivity", sa.Text()),  # low, medium, high
        sa.Column("evidence_flavour", sa.Text()),  # lived_experience, system_record, etc
        sa.Column("candidate_silos", sa.ARRAY(sa.Text())),  # {Q3, Q4, Q5}
        sa.Column("unit_hash", sa.Text()),  # Content hash
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )
    op.create_index("idx_event_units_doc", "event_units", ["doc_id"])
    op.create_index("idx_event_units_chunk", "event_units", ["chunk_id"])

    # =================================================================
    # 8. HASH COLUMNS ON EXISTING TABLES
    # =================================================================

    # Add signal_hash and document linkage to signals table
    # Note: signals table already exists in schema_v2_fixed.sql
    op.add_column("signals", sa.Column("signal_hash", sa.Text(), nullable=True))
    op.add_column("signals", sa.Column("doc_id", sa.Integer(), nullable=True))
    op.add_column("signals", sa.Column("event_unit_id", sa.Integer(), nullable=True))

    # Add hash to silo_classifications
    op.add_column("silo_classifications", sa.Column("hash", sa.Text(), nullable=True))

    # Add pattern_hash to patterns
    op.add_column("patterns", sa.Column("pattern_hash", sa.Text(), nullable=True))

    # =================================================================
    # 9. SIGNAL LINEAGE (Corrections, merges, splits)
    # =================================================================
    op.create_table(
        "signal_lineage",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("signal_id", sa.Text(), nullable=False),
        sa.Column("parent_signal_id", sa.Text()),
        sa.Column("change_reason", sa.Text()),  # CORRECTION, MERGE, SPLIT
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )
    op.create_index("idx_signal_lineage_signal", "signal_lineage", ["signal_id"])

    # =================================================================
    # 10. SIGNAL TTP MAP (Explicit mapping with provenance)
    # =================================================================
    op.create_table(
        "signal_ttp_map",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("signal_id", sa.Text(), nullable=False),
        sa.Column("ttp_id", sa.Text(), nullable=False),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id")),
        sa.Column("event_unit_id", sa.Integer(), sa.ForeignKey("event_units.event_unit_id")),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("processing_runs.run_id")),
        sa.Column("confidence", sa.Numeric()),  # 0-1
        sa.Column("rationale", sa.Text()),
        sa.Column("source_offset_start", sa.Integer()),
        sa.Column("source_offset_end", sa.Integer()),
        sa.Column("context_snippet", sa.Text()),
        sa.Column("model_version", sa.Text()),
        sa.Column("hash", sa.Text()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )
    op.create_index("idx_ttp_map_signal", "signal_ttp_map", ["signal_id"])
    op.create_index("idx_ttp_map_ttp", "signal_ttp_map", ["ttp_id"])

    # =================================================================
    # 11. TTP PROVENANCE (Proof text for mappings)
    # =================================================================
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
    op.create_index("idx_ttp_provenance_ttp", "ttp_provenance", ["ttp_id"])
    op.create_index("idx_ttp_provenance_signal", "ttp_provenance", ["signal_id"])

    # =================================================================
    # 12. INTELLIGENCE OUTPUTS (Report/export snapshots)
    # =================================================================
    op.create_table(
        "intelligence_outputs",
        sa.Column("output_id", sa.Integer(), primary_key=True),
        sa.Column("doc_id", sa.Integer(), sa.ForeignKey("documents.doc_id")),
        sa.Column("output_type", sa.Text(), nullable=False),  # report, export, dashboard
        sa.Column("audience_type", sa.Text(), nullable=False),  # internal, partner, public
        sa.Column("snapshot_time", sa.DateTime(), server_default=sa.func.now()),
        sa.Column("created_by", sa.Integer()),
        sa.Column("description", sa.Text()),
    )
    op.create_index("idx_outputs_doc", "intelligence_outputs", ["doc_id"])

    # =================================================================
    # 13. OUTPUT SIGNALS (Frozen signal state at output time)
    # =================================================================
    op.create_table(
        "output_signals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("output_id", sa.Integer(), sa.ForeignKey("intelligence_outputs.output_id", ondelete="CASCADE"), nullable=False),
        sa.Column("signal_id", sa.Text(), nullable=False),
        sa.Column("snapshot_payload", sa.JSON(), nullable=False),
        sa.Column("snapshot_hash", sa.Text(), nullable=False),
    )
    op.create_index("idx_output_signals_output", "output_signals", ["output_id"])

    # =================================================================
    # 14. DRIFT REPORTS (Nightly drift detection)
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
    op.create_index("idx_drift_reports_metric", "drift_reports", ["metric_name"])

    # =================================================================
    # 15. RISK SCORES (Separate from risk_configurations)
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
    op.create_index("idx_risk_scores_pattern", "risk_scores", ["pattern_id"])


def downgrade() -> None:
    # Drop tables in reverse order of creation
    op.drop_table("risk_scores")
    op.drop_table("drift_reports")
    op.drop_table("output_signals")
    op.drop_table("intelligence_outputs")
    op.drop_table("ttp_provenance")
    op.drop_table("signal_ttp_map")
    op.drop_table("signal_lineage")

    # Remove columns from existing tables
    op.drop_column("patterns", "pattern_hash")
    op.drop_column("silo_classifications", "hash")
    op.drop_column("signals", "event_unit_id")
    op.drop_column("signals", "doc_id")
    op.drop_column("signals", "signal_hash")

    # Drop document pipeline tables
    op.drop_table("event_units")
    op.drop_table("chunks")
    op.drop_table("text_extractions")
    op.drop_table("processing_runs")
    op.drop_table("custody_chain")
    op.drop_table("documents")
    op.drop_table("data_agreements")
