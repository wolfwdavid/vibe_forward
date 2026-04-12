"""
Core processing engine for Mechanistic Interpretability.
Analyzes model internals and circuits
"""

from __future__ import annotations

import hashlib
import math
import time
from collections import defaultdict
from typing import Any, Callable, Dict, List, Optional, Tuple

from .models import InterpretabilityEngineConfig, InterpretabilityEngineRecord, InterpretabilityEngineResult


class InterpretabilityEngineEngine:
    """
    Core engine that powers Mechanistic Interpretability.

    Handles data ingestion, processing pipeline, and result generation
    for interp results.
    """

    def __init__(self, config: Optional[InterpretabilityEngineConfig] = None) -> None:
        self.config = config or InterpretabilityEngineConfig()
        self._records: Dict[str, InterpretabilityEngineRecord] = {}
        self._pipeline: List[Callable] = []
        self._cache: Dict[str, Any] = {}
        self._counters: Dict[str, int] = defaultdict(int)

    # ── Record Management ──

    def ingest(self, source: str, data: Dict[str, Any], **kwargs: Any) -> InterpretabilityEngineRecord:
        record = InterpretabilityEngineRecord(source=source, data=data, **kwargs)
        self._records[record.record_id] = record
        self._counters["ingested"] += 1
        return record

    def ingest_batch(self, items: List[Dict[str, Any]]) -> List[InterpretabilityEngineRecord]:
        records = []
        for item in items:
            src = item.pop("source", "batch")
            records.append(self.ingest(src, item))
        return records

    def get_record(self, record_id: str) -> Optional[InterpretabilityEngineRecord]:
        return self._records.get(record_id)

    def list_records(
        self,
        status: Optional[str] = None,
        tag: Optional[str] = None,
        limit: int = 100,
    ) -> List[InterpretabilityEngineRecord]:
        results = list(self._records.values())
        if status:
            results = [r for r in results if r.status == status]
        if tag:
            results = [r for r in results if tag in r.tags]
        return sorted(results, key=lambda r: r.created_at, reverse=True)[:limit]

    def delete_record(self, record_id: str) -> bool:
        return self._records.pop(record_id, None) is not None

    # ── Processing Pipeline ──

    def add_step(self, fn: Callable) -> None:
        self._pipeline.append(fn)

    def clear_pipeline(self) -> None:
        self._pipeline.clear()

    def process(self, record: InterpretabilityEngineRecord) -> InterpretabilityEngineResult:
        start = time.time()
        result = InterpretabilityEngineResult()

        try:
            current = record.data.copy()
            for step in self._pipeline:
                current = step(current)

            # Default processing: score and classify
            score = self._compute_score(current)
            record.score = score
            record.update(status="processed")

            result.status = "success"
            result.records = [record]
            result.score = score
            result.summary = f"Processed interp results: score={score:.3f}"
            self._counters["processed"] += 1

        except Exception as exc:
            result.status = "error"
            result.errors.append(str(exc))
            self._counters["errors"] += 1

        result.processing_time_ms = (time.time() - start) * 1000
        return result

    def process_batch(self, records: List[InterpretabilityEngineRecord]) -> InterpretabilityEngineResult:
        start = time.time()
        all_results: List[InterpretabilityEngineRecord] = []
        errors: List[str] = []
        total_score = 0.0

        for i in range(0, len(records), self.config.batch_size):
            batch = records[i : i + self.config.batch_size]
            for record in batch:
                r = self.process(record)
                if r.success:
                    all_results.extend(r.records)
                    total_score += r.score
                else:
                    errors.extend(r.errors)

        n = len(all_results) or 1
        return InterpretabilityEngineResult(
            status="success" if not errors else "partial",
            records=all_results,
            score=total_score / n,
            summary=f"Batch processed {len(all_results)} interp results",
            processing_time_ms=(time.time() - start) * 1000,
            errors=errors,
        )

    # ── Search & Filter ──

    def search(self, query: str, top_k: int = 10) -> List[Tuple[InterpretabilityEngineRecord, float]]:
        query_lower = query.lower()
        scored = []
        for record in self._records.values():
            text = str(record.data).lower()
            if query_lower in text:
                relevance = text.count(query_lower) / max(len(text.split()), 1)
                scored.append((record, relevance))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def filter_by_score(
        self, min_score: float = 0.0, max_score: float = 1.0
    ) -> List[InterpretabilityEngineRecord]:
        return [
            r for r in self._records.values()
            if min_score <= r.score <= max_score
        ]

    # ── Cache ──

    def _cache_key(self, data: Any) -> str:
        return hashlib.md5(str(data).encode()).hexdigest()

    def cached_process(self, record: InterpretabilityEngineRecord) -> InterpretabilityEngineResult:
        key = self._cache_key(record.data)
        if self.config.enable_cache and key in self._cache:
            self._counters["cache_hits"] += 1
            return self._cache[key]
        result = self.process(record)
        if self.config.enable_cache and result.success:
            self._cache[key] = result
        return result

    # ── Scoring ──

    def _compute_score(self, data: Dict[str, Any]) -> float:
        if not data:
            return 0.0
        completeness = sum(1 for v in data.values() if v is not None) / max(len(data), 1)
        complexity = min(len(str(data)) / 1000, 1.0)
        return round(0.6 * completeness + 0.4 * complexity, 4)

    # ── Stats ──

    @property
    def counters(self) -> Dict[str, int]:
        return dict(self._counters)

    @property
    def record_count(self) -> int:
        return len(self._records)

    def reset(self) -> None:
        self._records.clear()
        self._cache.clear()
        self._counters.clear()
        self._pipeline.clear()

    def __repr__(self) -> str:
        return f"InterpretabilityEngineEngine(records={self.record_count}, steps={len(self._pipeline)})"
