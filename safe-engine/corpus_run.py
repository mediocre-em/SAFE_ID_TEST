#!/usr/bin/env python3
"""
SAFE Intelligence Engine - Corpus Runner

Batch processes documents through the full pipeline and tracks results.

Usage:
    python corpus_run.py [--manifest=PATH] [--label=LABEL] [--limit=N] [--parallel=N]

Examples:
    python corpus_run.py                           # Run all docs in corpus/manifest.json
    python corpus_run.py --limit=5                 # Run first 5 docs only
    python corpus_run.py --label="batch1-test"     # Custom run label
    python corpus_run.py --parallel=3              # Process 3 docs concurrently
"""

import os
import sys
import json
import time
import argparse
import csv
import requests
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

# Add parent directory for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.database import get_cursor
from backend.database.connection import init_connection_pool, close_pool

# =============================================================================
# CONFIGURATION
# =============================================================================

CORPUS_DIR = Path(__file__).parent / "corpus"
MANIFEST_FILE = CORPUS_DIR / "manifest.json"
RESULTS_DIR = Path(__file__).parent / "corpus_results"
GOLD_DIR = Path(__file__).parent / "gold"

# API endpoint
API_BASE_URL = os.getenv("SAFE_API_URL", "http://localhost:8000")

# Timeouts
INGEST_TIMEOUT = 30  # seconds for upload
POLL_INTERVAL = 2    # seconds between polls
MAX_POLL_TIME = 600  # 10 minutes max per document

# Pipeline phases in order
PHASES = ['EXTRACT', 'UNITISE', 'SIGNALS', 'SILOS', 'TTP', 'PATTERNS']


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def load_manifest(manifest_path: Path) -> List[Dict[str, Any]]:
    """Load corpus manifest file."""
    if not manifest_path.exists():
        print(f"ERROR: Manifest not found: {manifest_path}")
        sys.exit(1)

    with open(manifest_path) as f:
        return json.load(f)


def get_gold_doc_ids() -> set:
    """Get set of gold document IDs for eval integration."""
    gold_ids = set()
    if GOLD_DIR.exists():
        for json_file in GOLD_DIR.glob("*.json"):
            with open(json_file) as f:
                data = json.load(f)
                gold_ids.add(data.get("doc_id"))
    return gold_ids


def ingest_document(file_path: Path, metadata: Dict[str, Any]) -> Optional[int]:
    """
    Upload a document via the ingest API.

    Returns doc_id on success, None on failure.
    """
    if not file_path.exists():
        print(f"  ERROR: File not found: {file_path}")
        return None

    try:
        with open(file_path, 'rb') as f:
            files = {'file': (file_path.name, f)}
            data = {
                'intel_type': metadata.get('intel_type', 'unknown'),
                'doc_type': metadata.get('doc_type'),
                'external_ref': metadata.get('external_ref', file_path.stem),
                'jurisdiction': metadata.get('jurisdiction'),
            }
            # Remove None values
            data = {k: v for k, v in data.items() if v is not None}

            response = requests.post(
                f"{API_BASE_URL}/ingest/document",
                files=files,
                data=data,
                timeout=INGEST_TIMEOUT
            )

            if response.status_code == 200:
                result = response.json()
                return result.get('doc_id')
            else:
                print(f"  ERROR: Ingest failed ({response.status_code}): {response.text[:200]}")
                return None

    except requests.exceptions.RequestException as e:
        print(f"  ERROR: Request failed: {e}")
        return None


def poll_until_complete(doc_id: int, max_wait: int = MAX_POLL_TIME) -> Dict[str, Any]:
    """
    Poll until document processing is complete.

    Returns dict with phase timings and status.
    """
    start_time = time.time()
    phase_timings = {}
    last_phase = None

    while time.time() - start_time < max_wait:
        with get_cursor() as cursor:
            # Get all processing runs for this document
            cursor.execute(
                """
                SELECT phase, success, error_message,
                       started_at, finished_at,
                       EXTRACT(EPOCH FROM (finished_at - started_at)) * 1000 as duration_ms
                FROM processing_runs
                WHERE doc_id = %s
                ORDER BY started_at
                """,
                (doc_id,)
            )
            runs = cursor.fetchall()

            if not runs:
                time.sleep(POLL_INTERVAL)
                continue

            # Track phase timings
            for run in runs:
                phase = run['phase']
                if run['finished_at'] and phase not in phase_timings:
                    phase_timings[phase] = {
                        'success': run['success'],
                        'duration_ms': int(run['duration_ms'] or 0),
                        'error': run['error_message']
                    }

            # Check latest run
            latest = runs[-1]
            last_phase = latest['phase']

            # Complete when TTP phase succeeds (final phase before patterns)
            # Or when PATTERNS completes
            if latest['phase'] in ('TTP', 'PATTERNS') and latest['success'] is True:
                return {
                    'status': 'success',
                    'phase_timings': phase_timings,
                    'final_phase': latest['phase']
                }

            # Failed
            if latest['success'] is False:
                return {
                    'status': 'failed',
                    'phase_timings': phase_timings,
                    'final_phase': latest['phase'],
                    'failure_reason': latest['error_message']
                }

        time.sleep(POLL_INTERVAL)
        print(".", end="", flush=True)

    # Timeout
    return {
        'status': 'timeout',
        'phase_timings': phase_timings,
        'final_phase': last_phase,
        'failure_reason': f'Timeout after {max_wait}s'
    }


def get_document_counts(doc_id: int) -> Dict[str, int]:
    """Get counts of chunks, event_units, signals, patterns, ttps for a document."""
    counts = {
        'chunk_count': 0,
        'event_unit_count': 0,
        'signal_count': 0,
        'pattern_count': 0,
        'ttp_count': 0
    }

    with get_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM chunks WHERE doc_id = %s", (doc_id,))
        counts['chunk_count'] = cursor.fetchone()['count']

        cursor.execute("SELECT COUNT(*) FROM event_units WHERE doc_id = %s", (doc_id,))
        counts['event_unit_count'] = cursor.fetchone()['count']

        cursor.execute("SELECT COUNT(*) FROM signals WHERE doc_id = %s", (doc_id,))
        counts['signal_count'] = cursor.fetchone()['count']

        # Patterns linked to signals from this doc (using pattern_membership table)
        cursor.execute(
            """
            SELECT COUNT(DISTINCT pm.pattern_id)
            FROM pattern_membership pm
            JOIN signals s ON pm.signal_id = s.id
            WHERE s.doc_id = %s AND pm.removed_at IS NULL
            """,
            (doc_id,)
        )
        counts['pattern_count'] = cursor.fetchone()['count']

        # TTP mappings for signals from this doc (signal_ttp_map has doc_id directly)
        cursor.execute(
            """
            SELECT COUNT(DISTINCT ttp_id)
            FROM signal_ttp_map
            WHERE doc_id = %s
            """,
            (doc_id,)
        )
        counts['ttp_count'] = cursor.fetchone()['count']

    return counts


def run_eval_for_gold_doc(gold_doc_id: str, db_doc_id: int) -> Optional[Dict[str, float]]:
    """
    Run eval.py for a gold document and return metrics.

    This is a simplified version - in production you might call eval.py directly.
    """
    try:
        # Import eval functions
        from eval import (
            load_gold_documents,
            fetch_generated_data,
            compute_signal_metrics,
            compute_silo_accuracy,
            compute_ttp_metrics
        )

        # Find the gold doc
        gold_docs = load_gold_documents()
        gold_doc = next((d for d in gold_docs if d['doc_id'] == gold_doc_id), None)

        if not gold_doc:
            return None

        # Fetch generated data
        generated = fetch_generated_data(db_doc_id)

        # Compute metrics
        signal_metrics = compute_signal_metrics(
            gold_doc['expected_signals'],
            generated['signals']
        )

        q3_accuracy = compute_silo_accuracy(
            gold_doc['expected_signals'],
            generated['silo_classifications'],
            'Q3'
        )

        q4_accuracy = compute_silo_accuracy(
            gold_doc['expected_signals'],
            generated['silo_classifications'],
            'Q4'
        )

        ttp_metrics = compute_ttp_metrics(
            gold_doc['expected_signals'],
            generated['ttp_mappings']
        )

        return {
            'signal_precision': signal_metrics['precision'],
            'signal_recall': signal_metrics['recall'],
            'q3_accuracy': q3_accuracy,
            'q4_accuracy': q4_accuracy,
            'ttp_precision': ttp_metrics['precision']
        }

    except Exception as e:
        print(f"  Eval failed: {e}")
        return None


def store_corpus_result(
    run_label: str,
    doc_id: int,
    entry: Dict[str, Any],
    result: Dict[str, Any],
    counts: Dict[str, int],
    eval_metrics: Optional[Dict[str, float]] = None
) -> int:
    """Store a corpus run result in the database."""

    # Calculate total timing
    phase_timings = result.get('phase_timings', {})
    total_ms = sum(p.get('duration_ms', 0) for p in phase_timings.values())

    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO corpus_run_results (
                run_label, doc_id, source_path, intel_type, doc_type, jurisdiction,
                started_at, finished_at,
                extract_ms, unitise_ms, signals_ms, silos_ms, ttps_ms, patterns_ms, total_ms,
                chunk_count, event_unit_count, signal_count, pattern_count, ttp_count,
                status, failure_reason,
                is_gold_doc, signal_precision, signal_recall, q3_accuracy, q4_accuracy, ttp_precision
            ) VALUES (
                %s, %s, %s, %s, %s, %s,
                %s, %s,
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s,
                %s, %s, %s, %s, %s, %s
            )
            RETURNING id
            """,
            (
                run_label,
                doc_id,
                entry.get('path'),
                entry.get('intel_type'),
                entry.get('doc_type'),
                entry.get('jurisdiction'),
                datetime.now(timezone.utc),
                datetime.now(timezone.utc),
                phase_timings.get('EXTRACT', {}).get('duration_ms'),
                phase_timings.get('UNITISE', {}).get('duration_ms'),
                phase_timings.get('SIGNALS', {}).get('duration_ms'),
                phase_timings.get('SILOS', {}).get('duration_ms'),
                phase_timings.get('TTP', {}).get('duration_ms'),
                phase_timings.get('PATTERNS', {}).get('duration_ms'),
                total_ms,
                counts.get('chunk_count', 0),
                counts.get('event_unit_count', 0),
                counts.get('signal_count', 0),
                counts.get('pattern_count', 0),
                counts.get('ttp_count', 0),
                result.get('status'),
                result.get('failure_reason'),
                eval_metrics is not None,
                eval_metrics.get('signal_precision') if eval_metrics else None,
                eval_metrics.get('signal_recall') if eval_metrics else None,
                eval_metrics.get('q3_accuracy') if eval_metrics else None,
                eval_metrics.get('q4_accuracy') if eval_metrics else None,
                eval_metrics.get('ttp_precision') if eval_metrics else None,
            )
        )
        return cursor.fetchone()['id']


def log_pipeline_failure(
    doc_id: int,
    phase: str,
    error_type: str,
    error_message: str,
    run_id: Optional[int] = None
):
    """Log a pipeline failure to the database."""
    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO pipeline_failures (doc_id, run_id, phase, error_type, error_message)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (doc_id, run_id, phase, error_type, error_message[:1000] if error_message else None)
        )


def export_results_csv(run_label: str):
    """Export corpus results to CSV."""
    RESULTS_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = RESULTS_DIR / f"run_{run_label}_{timestamp}.csv"

    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT * FROM corpus_run_results
            WHERE run_label = %s
            ORDER BY id
            """,
            (run_label,)
        )
        rows = cursor.fetchall()

    if not rows:
        print(f"No results found for run_label: {run_label}")
        return None

    # Write CSV
    with open(csv_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        for row in rows:
            writer.writerow(dict(row))

    print(f"Results exported to: {csv_path}")
    return csv_path


def process_single_document(
    entry: Dict[str, Any],
    run_label: str,
    gold_doc_ids: set
) -> Dict[str, Any]:
    """
    Process a single document through the pipeline.

    Returns result dict for reporting.
    """
    source_path = entry.get('path')
    file_path = Path(source_path) if os.path.isabs(source_path) else CORPUS_DIR / source_path

    print(f"\n{'='*60}")
    print(f"Processing: {source_path}")
    print(f"  Type: {entry.get('intel_type')} / {entry.get('doc_type')}")
    print(f"{'='*60}")

    result = {
        'path': source_path,
        'doc_id': None,
        'status': 'failed',
        'error': None
    }

    # Step 1: Ingest
    print("1. Ingesting...", end=" ")
    doc_id = ingest_document(file_path, entry)

    if not doc_id:
        result['error'] = 'Ingest failed'
        print("FAILED")
        return result

    result['doc_id'] = doc_id
    print(f"doc_id={doc_id}")

    # Step 2: Poll until complete
    print("2. Processing", end="")
    pipeline_result = poll_until_complete(doc_id)
    print()

    result['status'] = pipeline_result['status']
    result['phase_timings'] = pipeline_result.get('phase_timings', {})

    if pipeline_result['status'] == 'failed':
        result['error'] = pipeline_result.get('failure_reason')
        # Log failure
        log_pipeline_failure(
            doc_id,
            pipeline_result.get('final_phase', 'unknown'),
            'pipeline_failure',
            result['error']
        )
        print(f"   FAILED at {pipeline_result.get('final_phase')}: {result['error']}")
    elif pipeline_result['status'] == 'timeout':
        result['error'] = pipeline_result.get('failure_reason')
        log_pipeline_failure(doc_id, 'timeout', 'timeout', result['error'])
        print(f"   TIMEOUT: {result['error']}")
    else:
        print(f"   SUCCESS ({pipeline_result.get('final_phase')})")

    # Step 3: Get counts
    print("3. Fetching counts...", end=" ")
    counts = get_document_counts(doc_id)
    result['counts'] = counts
    print(f"signals={counts['signal_count']}, ttps={counts['ttp_count']}")

    # Step 4: Check if gold doc and run eval
    eval_metrics = None
    # Check if this is a gold doc via manifest field or filename match
    gold_doc_id = entry.get('gold_doc_id')  # Direct from manifest
    if not gold_doc_id:
        # Fallback: try filename pattern matching
        for gid in gold_doc_ids:
            if gid and gid in source_path:
                gold_doc_id = gid
                break

    if gold_doc_id and pipeline_result['status'] == 'success':
        print("4. Running eval (gold doc)...", end=" ")
        eval_metrics = run_eval_for_gold_doc(gold_doc_id, doc_id)
        if eval_metrics:
            result['eval_metrics'] = eval_metrics
            print(f"P={eval_metrics['signal_precision']:.3f}, R={eval_metrics['signal_recall']:.3f}")
        else:
            print("SKIPPED")

    # Step 5: Store result
    print("5. Storing result...", end=" ")
    result_id = store_corpus_result(
        run_label, doc_id, entry,
        pipeline_result, counts, eval_metrics
    )
    print(f"result_id={result_id}")

    return result


# =============================================================================
# MAIN
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="SAFE Corpus Runner")
    parser.add_argument("--manifest", type=str, default=str(MANIFEST_FILE),
                       help="Path to manifest.json")
    parser.add_argument("--label", type=str,
                       default=datetime.now().strftime("%Y-%m-%d-%H%M"),
                       help="Run label for tracking")
    parser.add_argument("--limit", type=int, default=None,
                       help="Limit number of documents to process")
    parser.add_argument("--parallel", type=int, default=1,
                       help="Number of documents to process in parallel")
    parser.add_argument("--skip", type=int, default=0,
                       help="Skip first N documents")
    args = parser.parse_args()

    print("="*60)
    print("SAFE Intelligence Engine - Corpus Runner")
    print("="*60)

    # Initialize database
    print("\nInitializing database connection...")
    init_connection_pool()

    try:
        # Load manifest
        manifest_path = Path(args.manifest)
        print(f"Loading manifest from {manifest_path}...")
        entries = load_manifest(manifest_path)
        print(f"Found {len(entries)} documents in manifest")

        # Get gold doc IDs
        gold_doc_ids = get_gold_doc_ids()
        print(f"Gold documents: {len(gold_doc_ids)}")

        # Apply skip and limit
        if args.skip:
            entries = entries[args.skip:]
            print(f"Skipping first {args.skip} documents")

        if args.limit:
            entries = entries[:args.limit]
            print(f"Limited to {args.limit} documents")

        print(f"\nRun label: {args.label}")
        print(f"Processing {len(entries)} documents...")

        # Process documents
        results = []

        if args.parallel > 1:
            # Parallel processing
            print(f"\nRunning with {args.parallel} parallel workers...")
            with ThreadPoolExecutor(max_workers=args.parallel) as executor:
                futures = {
                    executor.submit(
                        process_single_document, entry, args.label, gold_doc_ids
                    ): entry
                    for entry in entries
                }

                for future in as_completed(futures):
                    entry = futures[future]
                    try:
                        result = future.result()
                        results.append(result)
                    except Exception as e:
                        print(f"ERROR processing {entry.get('path')}: {e}")
                        results.append({
                            'path': entry.get('path'),
                            'status': 'failed',
                            'error': str(e)
                        })
        else:
            # Sequential processing
            for entry in entries:
                try:
                    result = process_single_document(entry, args.label, gold_doc_ids)
                    results.append(result)
                except Exception as e:
                    print(f"ERROR: {e}")
                    results.append({
                        'path': entry.get('path'),
                        'status': 'failed',
                        'error': str(e)
                    })

        # Summary
        print("\n" + "="*60)
        print("CORPUS RUN SUMMARY")
        print("="*60)

        success = sum(1 for r in results if r.get('status') == 'success')
        partial = sum(1 for r in results if r.get('status') == 'partial')
        failed = sum(1 for r in results if r.get('status') in ('failed', 'timeout'))

        print(f"  Total:   {len(results)}")
        print(f"  Success: {success}")
        print(f"  Partial: {partial}")
        print(f"  Failed:  {failed}")

        if failed > 0:
            print("\nFailed documents:")
            for r in results:
                if r.get('status') in ('failed', 'timeout'):
                    print(f"  - {r.get('path')}: {r.get('error', 'Unknown')}")

        # Export CSV
        print("\n" + "="*60)
        export_results_csv(args.label)

        # Return exit code
        if failed == 0:
            print("\nAll documents processed successfully!")
            return 0
        elif success > 0:
            print(f"\nPartial success: {failed}/{len(results)} failed")
            return 1
        else:
            print("\nAll documents failed!")
            return 2

    except Exception as e:
        print(f"\nFATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 2

    finally:
        close_pool()


if __name__ == "__main__":
    sys.exit(main())
