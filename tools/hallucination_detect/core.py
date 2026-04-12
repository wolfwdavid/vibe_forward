"""
Hallucination Detector — orchestrator (Tool #10010).

Detects factual hallucinations in LLM output
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from .models import HallucinationDetectConfig, HallucinationDetectRecord, HallucinationDetectResult, HallucinationDetectStats
from .engine import HallucinationDetectEngine
from .analyzer import HallucinationDetectAnalyzer
from .validator import HallucinationDetectValidator
from .config import HallucinationDetectSettings
from .reporter import HallucinationDetectReporter


class HallucinationDetect:
    """
    Detects factual hallucinations in LLM output

    Orchestrates engine, analyzer, validator, and reporter into a
    unified API for working with hallucination flags.

    Example::

        tool = HallucinationDetect()
        result = tool.run({"source": "input", "data": {"key": "value"}})
        print(tool.report())
    """

    VERSION = "1.0.0"

    def __init__(
        self,
        config: Optional[HallucinationDetectConfig] = None,
        settings: Optional[HallucinationDetectSettings] = None,
    ) -> None:
        self.config = config or HallucinationDetectConfig()
        self.settings = settings or HallucinationDetectSettings()
        self._engine = HallucinationDetectEngine(self.config)
        self._analyzer = HallucinationDetectAnalyzer()
        self._validator = HallucinationDetectValidator()
        self._reporter = HallucinationDetectReporter()
        self._results: List[HallucinationDetectResult] = []
        self._created_at = time.time()

    # ══════════════════ Core Operations ══════════════════

    def run(self, input_data: Dict[str, Any]) -> HallucinationDetectResult:
        """Run the full pipeline: ingest → validate → process → analyze."""
        source = input_data.get("source", "manual")
        data = input_data.get("data", input_data)

        record = self._engine.ingest(source, data,
                                      tags=input_data.get("tags", []))

        if self.settings.is_feature_enabled("validation"):
            vr = self._validator.validate(record)
            if not vr.passed:
                return HallucinationDetectResult(
                    status="validation_failed",
                    errors=[v["message"] for v in vr.violations],
                )

        result = self._engine.process(record)
        self._results.append(result)
        return result

    def run_batch(self, items: List[Dict[str, Any]]) -> HallucinationDetectResult:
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

    def stats(self) -> HallucinationDetectStats:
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
            "tool_id": "tool_10010",
            "name": "HallucinationDetect",
            "title": "Hallucination Detector",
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
    def engine(self) -> HallucinationDetectEngine:
        return self._engine

    @property
    def analyzer(self) -> HallucinationDetectAnalyzer:
        return self._analyzer

    @property
    def validator(self) -> HallucinationDetectValidator:
        return self._validator

    @property
    def reporter(self) -> HallucinationDetectReporter:
        return self._reporter

    def __repr__(self) -> str:
        return f"HallucinationDetect(records={self._engine.record_count}, results={len(self._results)})"
