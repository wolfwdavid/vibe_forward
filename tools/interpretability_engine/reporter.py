"""
Reporting engine for Mechanistic Interpretability.
Generates text, dict, and summary reports for interp results.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .models import InterpretabilityEngineRecord, InterpretabilityEngineResult, InterpretabilityEngineStats


class InterpretabilityEngineReporter:
    """Generates reports from InterpretabilityEngine data."""

    DIVIDER = "=" * 60

    def summary_report(self, stats: InterpretabilityEngineStats) -> str:
        lines = [
            self.DIVIDER,
            f"  Mechanistic Interpretability — Summary Report",
            self.DIVIDER,
            f"  Total records:   {stats.total_records:,}",
            f"  Active:          {stats.active_records:,}",
            f"  Processed:       {stats.total_processed:,}",
            f"  Success rate:    {stats.success_rate:.1%}",
            f"  Avg score:       {stats.avg_score:.4f}",
            f"  Score range:     {stats.min_score:.4f} — {stats.max_score:.4f}",
            f"  Avg processing:  {stats.avg_processing_ms:.1f} ms",
            self.DIVIDER,
        ]
        if stats.tags_distribution:
            lines.append("  Tags:")
            for tag, count in sorted(stats.tags_distribution.items(), key=lambda x: -x[1])[:10]:
                lines.append(f"    {tag}: {count}")
            lines.append(self.DIVIDER)
        return "\n".join(lines)

    def result_report(self, result: InterpretabilityEngineResult) -> str:
        lines = [
            self.DIVIDER,
            f"  Mechanistic Interpretability — Result Report",
            self.DIVIDER,
            f"  Status:          {result.status}",
            f"  Records:         {result.record_count}",
            f"  Score:           {result.score:.4f}",
            f"  Processing time: {result.processing_time_ms:.1f} ms",
            f"  Summary:         {result.summary}",
        ]
        if result.errors:
            lines.append(f"  Errors:          {len(result.errors)}")
            for err in result.errors[:5]:
                lines.append(f"    - {err}")
        lines.append(self.DIVIDER)
        return "\n".join(lines)

    def record_table(
        self,
        records: List[InterpretabilityEngineRecord],
        columns: Optional[List[str]] = None,
        max_rows: int = 20,
    ) -> str:
        if not records:
            return "  (no records)"
        cols = columns or ["record_id", "source", "score", "status"]
        header = " | ".join(f"{c:>15}" for c in cols)
        sep = "-" * len(header)
        lines = [header, sep]
        for r in records[:max_rows]:
            vals = []
            for c in cols:
                v = getattr(r, c, r.data.get(c, ""))
                vals.append(f"{str(v)[:15]:>15}")
            lines.append(" | ".join(vals))
        if len(records) > max_rows:
            lines.append(f"  ... and {len(records) - max_rows} more")
        return "\n".join(lines)

    def full_report(
        self,
        stats: InterpretabilityEngineStats,
        result: Optional[InterpretabilityEngineResult] = None,
        records: Optional[List[InterpretabilityEngineRecord]] = None,
    ) -> str:
        parts = [self.summary_report(stats)]
        if result:
            parts.append(self.result_report(result))
        if records:
            parts.append("\n  Records:\n" + self.record_table(records))
        return "\n\n".join(parts)

    def to_dict(
        self,
        stats: InterpretabilityEngineStats,
        result: Optional[InterpretabilityEngineResult] = None,
    ) -> Dict[str, Any]:
        report: Dict[str, Any] = {"stats": stats.to_dict()}
        if result:
            report["result"] = result.to_dict()
        return report

    def __repr__(self) -> str:
        return "InterpretabilityEngineReporter()"
