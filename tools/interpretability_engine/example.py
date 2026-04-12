"""
Mechanistic Interpretability — Comprehensive Demonstration (Tool #10017).

Showcases ingestion, processing, validation, analysis, search,
outlier detection, trend analysis, and reporting using interp results.
"""

import sys
import os
import importlib

# Bootstrap imports
_pkg_dir = os.path.dirname(os.path.abspath(__file__))
_parent_dir = os.path.dirname(_pkg_dir)
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)

_pkg = importlib.import_module("10017_interpretability_engine")
InterpretabilityEngine = _pkg.InterpretabilityEngine


def separator(title: str) -> None:
    print(f"\n{"=" * 60}")
    print(f"  {title}")
    print(f"{"=" * 60}\n")


def main() -> None:
    print(f"Mechanistic Interpretability — Demo")
    print("=" * 60)

    tool = InterpretabilityEngine()
    print(f"Tool: {tool.info()['name']}")

    # ── 1. Ingest Data ──
    separator("1. Ingest Interp Results")

    samples = [
        {"source": "system_a", "data": {"type": "alpha", "value": 42, "priority": "high"}, "tags": ["critical"]},
        {"source": "system_b", "data": {"type": "beta", "value": 78, "priority": "medium"}, "tags": ["routine"]},
        {"source": "system_c", "data": {"type": "gamma", "value": 15, "priority": "low"}, "tags": ["minor"]},
        {"source": "system_a", "data": {"type": "delta", "value": 93, "priority": "high"}, "tags": ["critical", "urgent"]},
        {"source": "system_b", "data": {"type": "epsilon", "value": 56, "priority": "medium"}, "tags": ["routine"]},
    ]

    for sample in samples:
        result = tool.run(sample)
        print(f"  Ingested from {sample['source']}: {result.status} (score={result.score:.3f})")

    print(f"\n  Total records: {tool.info()['records']}")

    # ── 2. Batch Processing ──
    separator("2. Batch Processing")

    batch = [{"source": f"batch_{i}", "value": i * 10} for i in range(20)]
    batch_result = tool.run_batch(batch)
    print(f"  Batch status: {batch_result.status}")
    print(f"  Records processed: {batch_result.record_count}")
    print(f"  Processing time: {batch_result.processing_time_ms:.1f} ms")

    # ── 3. Search ──
    separator("3. Search")

    results = tool.search("alpha")
    print(f"  Search 'alpha': {len(results)} results")
    for record, score in results[:3]:
        print(f"    [{score:.4f}] {record.source}: {str(record.data)[:60]}")

    # ── 4. Statistics ──
    separator("4. Statistics")

    stats = tool.stats()
    print(f"  Total:     {stats.total_records}")
    print(f"  Processed: {stats.total_processed}")
    print(f"  Avg score: {stats.avg_score:.4f}")
    print(f"  Range:     {stats.min_score:.4f} — {stats.max_score:.4f}")

    # ── 5. Top Records ──
    separator("5. Top Records")

    top = tool.top_records(k=5)
    for rank, record in top:
        print(f"  #{rank} [{record.score:.4f}] {record.source}")

    # ── 6. Outliers ──
    separator("6. Outlier Detection")

    outliers = tool.find_outliers(z=1.5)
    print(f"  Found {len(outliers)} outliers (z > 1.5)")
    for r in outliers[:3]:
        print(f"    {r.record_id[:8]}... score={r.score:.4f}")

    # ── 7. Report ──
    separator("7. Full Report")

    print(tool.report())

    # ── Done ──
    separator("DEMO COMPLETE")

    info = tool.info()
    print(f"  Tool:    {info['name']}")
    print(f"  Records: {info['records']}")
    print(f"  Results: {info['results']}")
    print(f"  Uptime:  {info['uptime_seconds']}s")


if __name__ == "__main__":
    main()
