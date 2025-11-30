#!/usr/bin/env python3
"""
SAFE Intelligence Engine - Evaluation Harness

This script:
1. Wipes previous eval runs for gold documents
2. Ingests gold documents through the full pipeline
3. Polls until processing completes
4. Compares generated outputs to gold annotations
5. Stores metrics in eval_reports table
6. Exits non-zero if metrics drop below thresholds

Usage:
    python eval.py [--doc=DOC_ID] [--verbose]

Exit codes:
    0 - All metrics pass thresholds
    1 - One or more metrics below threshold
    2 - Pipeline or system error
"""

import os
import sys
import json
import time
import argparse
import hashlib
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import math
import uuid

# Add parent directory for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.database import get_cursor
from backend.database.connection import init_connection_pool, close_pool, get_default_tenant_id
from backend.storage import get_storage_client
from backend.queue import get_job_queue

# =============================================================================
# CONFIGURATION
# =============================================================================

GOLD_DIR = Path(__file__).parent / "gold"
PROMPTS_VERSION_FILE = Path(__file__).parent / "prompts" / "version.json"

# Thresholds (from gold doc annotations, configurable)
DEFAULT_THRESHOLDS = {
    "signal_precision_min": 0.75,
    "signal_recall_min": 0.75,
    "q3_accuracy_min": 0.70,
    "q4_accuracy_min": 0.70,
    "ttp_precision_min": 0.80,
}

# Similarity threshold for text matching (cosine or Jaccard)
TEXT_SIMILARITY_THRESHOLD = 0.85

# Polling settings
POLL_INTERVAL = 2  # seconds
MAX_POLL_TIME = 300  # 5 minutes max per document


# =============================================================================
# TEXT SIMILARITY FUNCTIONS
# =============================================================================

def tokenize(text: str) -> set:
    """Simple whitespace tokenizer with lowercasing."""
    return set(text.lower().split())


def jaccard_similarity(text1: str, text2: str) -> float:
    """Compute Jaccard similarity between two texts."""
    tokens1 = tokenize(text1)
    tokens2 = tokenize(text2)

    if not tokens1 and not tokens2:
        return 1.0
    if not tokens1 or not tokens2:
        return 0.0

    intersection = len(tokens1 & tokens2)
    union = len(tokens1 | tokens2)

    return intersection / union if union > 0 else 0.0


def cosine_similarity(text1: str, text2: str) -> float:
    """Compute cosine similarity using term frequency."""
    tokens1 = text1.lower().split()
    tokens2 = text2.lower().split()

    # Build term frequency vectors
    all_tokens = set(tokens1) | set(tokens2)

    if not all_tokens:
        return 1.0

    vec1 = {t: tokens1.count(t) for t in all_tokens}
    vec2 = {t: tokens2.count(t) for t in all_tokens}

    # Compute dot product and magnitudes
    dot_product = sum(vec1[t] * vec2[t] for t in all_tokens)
    mag1 = math.sqrt(sum(v**2 for v in vec1.values()))
    mag2 = math.sqrt(sum(v**2 for v in vec2.values()))

    if mag1 == 0 or mag2 == 0:
        return 0.0

    return dot_product / (mag1 * mag2)


def text_matches(expected: str, actual: str, threshold: float = TEXT_SIMILARITY_THRESHOLD) -> bool:
    """Check if two texts match using combined similarity metrics."""
    jaccard = jaccard_similarity(expected, actual)
    cosine = cosine_similarity(expected, actual)

    # Use the higher of the two scores
    best_score = max(jaccard, cosine)
    return best_score >= threshold


# =============================================================================
# GOLD DOCUMENT LOADING
# =============================================================================

def load_gold_documents() -> List[Dict[str, Any]]:
    """Load all gold documents and their annotations."""
    gold_docs = []

    if not GOLD_DIR.exists():
        print(f"ERROR: Gold directory not found: {GOLD_DIR}")
        sys.exit(2)

    # Find all .json annotation files
    for json_file in sorted(GOLD_DIR.glob("*.json")):
        txt_file = json_file.with_suffix(".txt")

        if not txt_file.exists():
            print(f"WARNING: No .txt file for {json_file.name}, skipping")
            continue

        with open(json_file) as f:
            annotation = json.load(f)

        with open(txt_file) as f:
            content = f.read()

        gold_docs.append({
            "doc_id": annotation.get("doc_id"),
            "doc_type": annotation.get("doc_type"),
            "description": annotation.get("description"),
            "content": content,
            "txt_path": str(txt_file),
            "annotation_path": str(json_file),
            "expected_signals": annotation.get("expected_signals", []),
            "thresholds": annotation.get("thresholds", DEFAULT_THRESHOLDS),
        })

    return gold_docs


# =============================================================================
# DATABASE OPERATIONS
# =============================================================================

def wipe_previous_eval_data(gold_doc_id: str) -> int:
    """
    Remove any previous eval data for a gold document.
    Returns count of deleted items.
    """
    deleted = 0

    with get_cursor() as cursor:
        # Find documents with this gold_doc_id in metadata
        cursor.execute(
            """
            SELECT doc_id FROM documents
            WHERE external_ref LIKE %s
            """,
            (f"eval_{gold_doc_id}%",)
        )
        docs = cursor.fetchall()

        for doc in docs:
            doc_id = doc['doc_id']

            # Delete signals first (cascades)
            cursor.execute(
                "DELETE FROM signals WHERE doc_id = %s",
                (doc_id,)
            )
            deleted += cursor.rowcount

            # Delete event units
            cursor.execute(
                "DELETE FROM event_units WHERE doc_id = %s",
                (doc_id,)
            )

            # Delete processing runs
            cursor.execute(
                "DELETE FROM processing_runs WHERE doc_id = %s",
                (doc_id,)
            )

            # Delete custody chain
            cursor.execute(
                "DELETE FROM custody_chain WHERE doc_id = %s",
                (doc_id,)
            )

            # Delete document
            cursor.execute(
                "DELETE FROM documents WHERE doc_id = %s",
                (doc_id,)
            )
            deleted += 1

    return deleted


def ingest_gold_document(gold_doc: Dict[str, Any]) -> int:
    """
    Ingest a gold document into the system.
    Returns the doc_id.
    """
    from backend.utils import hash_bytes

    content_bytes = gold_doc["content"].encode('utf-8')
    ingest_hash = hash_bytes(content_bytes)

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    external_ref = f"eval_{gold_doc['doc_id']}_{timestamp}"

    storage_client = get_storage_client()
    job_queue = get_job_queue()

    with get_cursor() as cursor:
        # Insert document
        cursor.execute(
            """
            INSERT INTO documents (
                external_ref, intel_type, doc_type,
                hash, ingest_hash, storage_path
            ) VALUES (%s, %s, %s, %s, %s, 'pending')
            RETURNING doc_id
            """,
            (
                external_ref,
                "research",  # Default intel type for eval
                gold_doc.get("doc_type", "evaluation_document"),
                ingest_hash,
                ingest_hash,
            )
        )
        doc_id = cursor.fetchone()['doc_id']

        # Store in MinIO
        storage_path = storage_client.store_document(
            doc_id=doc_id,
            file_data=content_bytes,
            filename=f"{gold_doc['doc_id']}.txt",
            content_type="text/plain",
        )

        # Update storage path
        cursor.execute(
            "UPDATE documents SET storage_path = %s WHERE doc_id = %s",
            (storage_path, doc_id)
        )

        # Create custody chain event
        cursor.execute(
            """
            INSERT INTO custody_chain (doc_id, event_type, event_details)
            VALUES (%s, 'EVAL_INGEST', %s)
            """,
            (doc_id, f"Eval harness ingested gold doc: {gold_doc['doc_id']}")
        )

        # Create processing run for extraction
        cursor.execute(
            """
            INSERT INTO processing_runs (doc_id, phase, tool_name)
            VALUES (%s, 'EXTRACT', 'pending')
            RETURNING run_id
            """,
            (doc_id,)
        )
        run_id = cursor.fetchone()['run_id']

    # Enqueue extraction job
    job_queue.enqueue_extract(doc_id=doc_id, run_id=run_id)

    return doc_id


def poll_until_complete(doc_id: int, max_wait: int = MAX_POLL_TIME) -> bool:
    """
    Poll until document processing is complete.
    Returns True if complete, False if timed out.
    """
    start_time = time.time()

    while time.time() - start_time < max_wait:
        with get_cursor() as cursor:
            # Check if TTP phase is complete (final phase)
            cursor.execute(
                """
                SELECT phase, success, error_message
                FROM processing_runs
                WHERE doc_id = %s
                ORDER BY started_at DESC
                LIMIT 1
                """,
                (doc_id,)
            )
            latest = cursor.fetchone()

            if latest:
                # Complete when TTP phase succeeds or any phase fails
                if latest['phase'] == 'TTP' and latest['success'] is True:
                    return True
                if latest['success'] is False:
                    print(f"  Pipeline failed at {latest['phase']}: {latest['error_message']}")
                    return False

        time.sleep(POLL_INTERVAL)
        print(".", end="", flush=True)

    print(f"\n  Timeout after {max_wait}s")
    return False


def fetch_generated_data(doc_id: int) -> Dict[str, Any]:
    """Fetch all generated signals, silo classifications, and TTP mappings."""
    result = {
        "signals": [],
        "silo_classifications": [],
        "ttp_mappings": [],
    }

    with get_cursor() as cursor:
        # Fetch signals
        cursor.execute(
            """
            SELECT s.id, s.external_id, s.original_content,
                   sp.source_metadata
            FROM signals s
            LEFT JOIN signal_provenance sp ON s.id = sp.signal_id
            WHERE s.doc_id = %s
            """,
            (doc_id,)
        )
        for row in cursor.fetchall():
            metadata = row.get('source_metadata', {}) or {}
            if isinstance(metadata, str):
                metadata = json.loads(metadata)

            result["signals"].append({
                "signal_id": str(row['id']),
                "external_id": row['external_id'],
                "content": row['original_content'],
                "harm_domains": metadata.get("harm_domains", []),
            })

        # Fetch silo classifications
        cursor.execute(
            """
            SELECT sc.signal_id, sc.silo_code, sc.domain_classification,
                   sc.confidence_band, sc.metadata
            FROM silo_classifications sc
            JOIN signals s ON sc.signal_id = s.id
            WHERE s.doc_id = %s
            """,
            (doc_id,)
        )
        for row in cursor.fetchall():
            result["silo_classifications"].append({
                "signal_id": str(row['signal_id']),
                "silo_code": row['silo_code'],
                "domain": row['domain_classification'],
                "confidence": row['confidence_band'],
            })

        # Fetch TTP mappings
        cursor.execute(
            """
            SELECT stm.signal_id, t.ttp_code, stm.confidence
            FROM signal_ttp_map stm
            JOIN ttps t ON stm.ttp_id = t.id
            JOIN signals s ON stm.signal_id = s.id
            WHERE s.doc_id = %s
            """,
            (doc_id,)
        )
        for row in cursor.fetchall():
            result["ttp_mappings"].append({
                "signal_id": str(row['signal_id']),
                "ttp_code": row['ttp_code'],
                "confidence": float(row['confidence']),
            })

    return result


# =============================================================================
# EVALUATION METRICS
# =============================================================================

def compute_signal_metrics(
    expected_signals: List[Dict],
    generated_signals: List[Dict]
) -> Dict[str, Any]:
    """
    Compute precision and recall for signal extraction.
    Uses text similarity matching for behaviour_text.
    """
    true_positives = 0
    false_positives = 0
    false_negatives = 0
    matches = []

    # Track which generated signals matched
    matched_generated = set()

    for expected in expected_signals:
        expected_text = expected.get("behaviour_text", "")
        found = False

        for i, generated in enumerate(generated_signals):
            if i in matched_generated:
                continue

            gen_text = generated.get("content", "")

            if text_matches(expected_text, gen_text):
                true_positives += 1
                matched_generated.add(i)
                matches.append({
                    "expected_id": expected.get("signal_id"),
                    "generated_id": generated.get("signal_id"),
                    "similarity": max(
                        jaccard_similarity(expected_text, gen_text),
                        cosine_similarity(expected_text, gen_text)
                    ),
                })
                found = True
                break

        if not found:
            false_negatives += 1

    # Unmatched generated signals are false positives
    false_positives = len(generated_signals) - len(matched_generated)

    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0

    return {
        "precision": precision,
        "recall": recall,
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "matches": matches,
    }


def compute_silo_accuracy(
    expected_signals: List[Dict],
    silo_classifications: List[Dict],
    silo_code: str
) -> float:
    """
    Compute accuracy for a specific silo (Q3 or Q4).

    For each expected signal that should have this silo,
    check if a generated signal was classified into it.
    """
    # Get expected signals for this silo
    expected_in_silo = [
        s for s in expected_signals
        if silo_code in s.get("expected_silos", [])
    ]

    if not expected_in_silo:
        return 1.0  # No expectations = perfect

    # Get signal IDs classified into this silo
    classified_signal_ids = set(
        c["signal_id"] for c in silo_classifications
        if c["silo_code"] == silo_code
    )

    # This is approximate - we're checking if the system classifies
    # *any* signals into this silo when expected
    # A more rigorous check would match specific signals

    if not classified_signal_ids:
        return 0.0  # Expected some but got none

    # Rough accuracy: proportion of expected silos that got at least one classification
    return min(1.0, len(classified_signal_ids) / len(expected_in_silo))


def compute_ttp_metrics(
    expected_signals: List[Dict],
    ttp_mappings: List[Dict]
) -> Dict[str, float]:
    """
    Compute TTP precision and recall.
    Uses exact match for TTP codes.
    """
    # Build set of expected TTPs
    expected_ttps = set()
    for sig in expected_signals:
        for ttp in sig.get("expected_ttps", []):
            expected_ttps.add(ttp)

    # Build set of generated TTPs
    generated_ttps = set(m["ttp_code"] for m in ttp_mappings)

    true_positives = len(expected_ttps & generated_ttps)
    false_positives = len(generated_ttps - expected_ttps)
    false_negatives = len(expected_ttps - generated_ttps)

    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0

    return {
        "precision": precision,
        "recall": recall,
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "expected_ttps": list(expected_ttps),
        "generated_ttps": list(generated_ttps),
        "matched_ttps": list(expected_ttps & generated_ttps),
        "missed_ttps": list(expected_ttps - generated_ttps),
        "unexpected_ttps": list(generated_ttps - expected_ttps),
    }


# =============================================================================
# EVAL REPORT STORAGE
# =============================================================================

def get_prompt_version() -> str:
    """Get current prompt version from version.json."""
    if PROMPTS_VERSION_FILE.exists():
        with open(PROMPTS_VERSION_FILE) as f:
            data = json.load(f)
            return data.get("version", "unknown")
    return "unknown"


def store_eval_report(
    gold_doc_id: str,
    db_doc_id: int,
    metrics: Dict[str, Any],
    passed: bool,
    model_version: str = "mcp_v1"
) -> int:
    """Store evaluation report in database."""
    prompt_version = get_prompt_version()

    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO eval_reports (
                gold_doc_id, db_doc_id, model_version, prompt_version,
                signal_precision, signal_recall,
                q3_accuracy, q4_accuracy,
                ttp_precision, ttp_recall,
                passed, diff_results
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING run_id
            """,
            (
                gold_doc_id,
                db_doc_id,
                model_version,
                prompt_version,
                metrics["signal_precision"],
                metrics["signal_recall"],
                metrics["q3_accuracy"],
                metrics["q4_accuracy"],
                metrics["ttp_precision"],
                metrics["ttp_recall"],
                passed,
                json.dumps(metrics),
            )
        )
        return cursor.fetchone()['run_id']


def get_last_eval_report(gold_doc_id: str) -> Optional[Dict[str, Any]]:
    """Get the last eval report for comparison."""
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT * FROM eval_reports
            WHERE gold_doc_id = %s
            ORDER BY timestamp DESC
            LIMIT 1 OFFSET 1
            """,
            (gold_doc_id,)
        )
        return cursor.fetchone()


# =============================================================================
# MAIN EVAL FUNCTION
# =============================================================================

def evaluate_document(gold_doc: Dict[str, Any], verbose: bool = False) -> Tuple[Dict[str, Any], bool]:
    """
    Run evaluation for a single gold document.
    Returns (metrics_dict, passed_bool).
    """
    doc_id = gold_doc["doc_id"]
    thresholds = gold_doc.get("thresholds", DEFAULT_THRESHOLDS)

    print(f"\n{'='*60}")
    print(f"Evaluating: {doc_id}")
    print(f"Description: {gold_doc.get('description', 'N/A')}")
    print(f"Expected signals: {len(gold_doc['expected_signals'])}")
    print(f"{'='*60}")

    # Step 1: Wipe previous data
    print("\n1. Wiping previous eval data...", end=" ")
    deleted = wipe_previous_eval_data(doc_id)
    print(f"Deleted {deleted} items")

    # Step 2: Ingest document
    print("2. Ingesting document...", end=" ")
    db_doc_id = ingest_gold_document(gold_doc)
    print(f"doc_id={db_doc_id}")

    # Step 3: Poll until complete
    print("3. Processing through pipeline", end="")
    complete = poll_until_complete(db_doc_id)
    print()

    if not complete:
        print("   ERROR: Pipeline did not complete")
        return {"error": "pipeline_incomplete"}, False

    print("   Complete!")

    # Step 4: Fetch generated data
    print("4. Fetching generated data...", end=" ")
    generated = fetch_generated_data(db_doc_id)
    print(f"{len(generated['signals'])} signals, {len(generated['silo_classifications'])} classifications, {len(generated['ttp_mappings'])} TTP mappings")

    # Step 5: Compute metrics
    print("5. Computing metrics...")

    signal_metrics = compute_signal_metrics(
        gold_doc["expected_signals"],
        generated["signals"]
    )

    q3_accuracy = compute_silo_accuracy(
        gold_doc["expected_signals"],
        generated["silo_classifications"],
        "Q3"
    )

    q4_accuracy = compute_silo_accuracy(
        gold_doc["expected_signals"],
        generated["silo_classifications"],
        "Q4"
    )

    ttp_metrics = compute_ttp_metrics(
        gold_doc["expected_signals"],
        generated["ttp_mappings"]
    )

    metrics = {
        "gold_doc_id": doc_id,
        "db_doc_id": db_doc_id,
        "signal_precision": signal_metrics["precision"],
        "signal_recall": signal_metrics["recall"],
        "signal_details": signal_metrics,
        "q3_accuracy": q3_accuracy,
        "q4_accuracy": q4_accuracy,
        "ttp_precision": ttp_metrics["precision"],
        "ttp_recall": ttp_metrics["recall"],
        "ttp_details": ttp_metrics,
        "generated_counts": {
            "signals": len(generated["signals"]),
            "silo_classifications": len(generated["silo_classifications"]),
            "ttp_mappings": len(generated["ttp_mappings"]),
        },
        "expected_counts": {
            "signals": len(gold_doc["expected_signals"]),
        },
    }

    # Step 6: Check thresholds
    print("\n6. Threshold check:")
    passed = True

    checks = [
        ("Signal Precision", metrics["signal_precision"], thresholds["signal_precision_min"]),
        ("Signal Recall", metrics["signal_recall"], thresholds["signal_recall_min"]),
        ("Q3 Accuracy", metrics["q3_accuracy"], thresholds["q3_accuracy_min"]),
        ("Q4 Accuracy", metrics["q4_accuracy"], thresholds["q4_accuracy_min"]),
        ("TTP Precision", metrics["ttp_precision"], thresholds["ttp_precision_min"]),
    ]

    for name, value, threshold in checks:
        status = "PASS" if value >= threshold else "FAIL"
        if value < threshold:
            passed = False
        print(f"   {name}: {value:.3f} (threshold: {threshold}) [{status}]")

    # Step 7: Store report
    print("\n7. Storing eval report...", end=" ")
    report_id = store_eval_report(doc_id, db_doc_id, metrics, passed)
    print(f"report_id={report_id}")

    # Step 8: Compare to previous (if exists)
    previous = get_last_eval_report(doc_id)
    if previous:
        print("\n8. Comparison to previous run:")
        drift = {
            "signal_precision": metrics["signal_precision"] - (previous.get("signal_precision") or 0),
            "signal_recall": metrics["signal_recall"] - (previous.get("signal_recall") or 0),
            "q3_accuracy": metrics["q3_accuracy"] - (previous.get("q3_accuracy") or 0),
            "q4_accuracy": metrics["q4_accuracy"] - (previous.get("q4_accuracy") or 0),
            "ttp_precision": metrics["ttp_precision"] - (previous.get("ttp_precision") or 0),
        }

        for name, diff in drift.items():
            arrow = "↑" if diff > 0 else "↓" if diff < 0 else "="
            print(f"   {name}: {diff:+.3f} {arrow}")

        metrics["drift"] = drift

    if verbose:
        print("\n--- Verbose Details ---")
        print(f"Signal matches: {signal_metrics.get('matches', [])}")
        print(f"Missed TTPs: {ttp_metrics.get('missed_ttps', [])}")
        print(f"Unexpected TTPs: {ttp_metrics.get('unexpected_ttps', [])}")

    return metrics, passed


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="SAFE Evaluation Harness")
    parser.add_argument("--doc", type=str, help="Run only for specific gold doc ID")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--dry-run", action="store_true", help="Show gold docs without running eval")
    args = parser.parse_args()

    print("="*60)
    print("SAFE Intelligence Engine - Evaluation Harness")
    print("="*60)

    # Initialize database
    print("\nInitializing database connection...")
    init_connection_pool()

    try:
        # Load gold documents
        print(f"Loading gold documents from {GOLD_DIR}...")
        gold_docs = load_gold_documents()
        print(f"Found {len(gold_docs)} gold documents")

        if args.dry_run:
            print("\n--- DRY RUN: Gold Documents ---")
            for doc in gold_docs:
                print(f"  - {doc['doc_id']}: {doc.get('description', 'N/A')}")
                print(f"    Signals: {len(doc['expected_signals'])}")
            return 0

        # Filter if specific doc requested
        if args.doc:
            gold_docs = [d for d in gold_docs if d["doc_id"] == args.doc]
            if not gold_docs:
                print(f"ERROR: Gold doc '{args.doc}' not found")
                return 2

        # Run evaluations
        all_passed = True
        all_metrics = []

        for gold_doc in gold_docs:
            metrics, passed = evaluate_document(gold_doc, verbose=args.verbose)
            all_metrics.append(metrics)
            if not passed:
                all_passed = False

        # Summary
        print("\n" + "="*60)
        print("EVALUATION SUMMARY")
        print("="*60)

        for m in all_metrics:
            status = "PASS" if m.get("signal_precision", 0) >= DEFAULT_THRESHOLDS["signal_precision_min"] else "FAIL"
            print(f"  {m.get('gold_doc_id')}: Signal P={m.get('signal_precision', 0):.3f}, R={m.get('signal_recall', 0):.3f}, TTP P={m.get('ttp_precision', 0):.3f} [{status}]")

        print("\n" + "="*60)
        if all_passed:
            print("RESULT: ALL THRESHOLDS PASSED")
            return 0
        else:
            print("RESULT: ONE OR MORE THRESHOLDS FAILED")
            return 1

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        return 2

    finally:
        close_pool()


if __name__ == "__main__":
    sys.exit(main())
