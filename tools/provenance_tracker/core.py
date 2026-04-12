"""
Content Provenance Tracker — orchestrator (Tool #10203).

Tracks AI content provenance with C2PA standards
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from .models import ProvenanceTrackerConfig, ProvenanceTrackerRecord, ProvenanceTrackerResult, ProvenanceTrackerStats
from .engine import ProvenanceTrackerEngine
from .analyzer import ProvenanceTrackerAnalyzer
from .validator import ProvenanceTrackerValidator
from .config import ProvenanceTrackerSettings
from .reporter import ProvenanceTrackerReporter


class ProvenanceTracker:
    """
    Tracks AI content provenance with C2PA standards

    Orchestrates engine, analyzer, validator, and reporter into a
    unified API for working with provenance records.

    Example::

        tool = ProvenanceTracker()
        result = tool.run({"source": "input", "data": {"key": "value"}})
        print(tool.report())
    """

    VERSION = "1.0.0"

    def __init__(
        self,
        config: Optional[ProvenanceTrackerConfig] = None,
        settings: Optional[ProvenanceTrackerSettings] = None,
    ) -> None:
        self.config = config or ProvenanceTrackerConfig()
        self.settings = settings or ProvenanceTrackerSettings()
        self._engine = ProvenanceTrackerEngine(self.config)
        self._analyzer = ProvenanceTrackerAnalyzer()
        self._validator = ProvenanceTrackerValidator()
        self._reporter = ProvenanceTrackerReporter()
        self._results: List[ProvenanceTrackerResult] = []
        self._created_at = time.time()

    # ══════════════════ Core Operations ══════════════════

    def run(self, input_data: Dict[str, Any]) -> ProvenanceTrackerResult:
        """Run the full pipeline: ingest → validate → process → analyze."""
        source = input_data.get("source", "manual")
        data = input_data.get("data", input_data)

        record = self._engine.ingest(source, data,
                                      tags=input_data.get("tags", []))

        if self.settings.is_feature_enabled("validation"):
            vr = self._validator.validate(record)
            if not vr.passed:
                return ProvenanceTrackerResult(
                    status="validation_failed",
                    errors=[v["message"] for v in vr.violations],
                )

        result = self._engine.process(record)
        self._results.append(result)
        return result

    def run_batch(self, items: List[Dict[str, Any]]) -> ProvenanceTrackerResult:
        """Run pipeline on a batch of inputs."""
        records = self._engine.ingest_batch(
            [{"source": it.get("source", "batch"), **it} for it in items]
        )
        result = self._engine.process_batch(records)
        self._results.append(result)
        return result

    # ══════════════════ Query ══════════════════

    def search(self, query: str, top_k: int = 10):
        return self._engine.search(query, top_k)

    def get_record(self, record_id: str):
        return self._engine.get_record(record_id)

    def list_records(self, **kwargs):
        return self._engine.list_records(**kwargs)

    # ══════════════════ Analysis ══════════════════

    def stats(self) -> ProvenanceTrackerStats:
        records = self._engine.list_records(limit=100000)
        return self._analyzer.compute_stats(records)

    def top_records(self, k: int = 10):
        records = self._engine.list_records(limit=100000)
        return self._analyzer.rank(records, top_k=k)

    def find_outliers(self, z: float = 2.0):
        records = self._engine.list_records(limit=100000)
        return self._analyzer.find_outliers(records, z_threshold=z)

    def trends(self, window: int = 5):
        records = self._engine.list_records(limit=100000)
        return self._analyzer.detect_trends(records, window=window)

    # ══════════════════ Reporting ══════════════════

    def report(self) -> str:
        s = self.stats()
        last = self._results[-1] if self._results else None
        return self._reporter.full_report(s, result=last)

    def report_dict(self) -> Dict[str, Any]:
        s = self.stats()
        last = self._results[-1] if self._results else None
        return self._reporter.to_dict(s, result=last)

    # ══════════════════ Info ══════════════════

    def info(self) -> Dict[str, Any]:
        return {
            "tool_id": "tool_10203",
            "name": "ProvenanceTracker",
            "title": "Content Provenance Tracker",
            "version": self.VERSION,
            "records": self._engine.record_count,
            "results": len(self._results),
            "uptime_seconds": round(time.time() - self._created_at, 1),
            "config": self.config.__dict__ if hasattr(self.config, "__dict__") else {},
        }

    def reset(self) -> None:
        self._engine.reset()
        self._results.clear()

    @property
    def engine(self) -> ProvenanceTrackerEngine:
        return self._engine

    @property
    def analyzer(self) -> ProvenanceTrackerAnalyzer:
        return self._analyzer

    @property
    def validator(self) -> ProvenanceTrackerValidator:
        return self._validator

    @property
    def reporter(self) -> ProvenanceTrackerReporter:
        return self._reporter

    def __repr__(self) -> str:
        return f"ProvenanceTracker(records={self._engine.record_count}, results={len(self._results)})"
