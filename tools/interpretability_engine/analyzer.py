"""
Analysis engine for Mechanistic Interpretability.
Provides scoring, statistics, comparison, and insight generation for interp results.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Tuple

from .models import InterpretabilityEngineRecord, InterpretabilityEngineStats


class InterpretabilityEngineAnalyzer:
    """
    Analyzes interp results with statistical methods, scoring, and pattern detection.
    """

    def __init__(self) -> None:
        self._history: List[Dict[str, Any]] = []

    # ── Statistics ──

    def compute_stats(self, records: List[InterpretabilityEngineRecord]) -> InterpretabilityEngineStats:
        if not records:
            return InterpretabilityEngineStats()

        scores = [r.score for r in records]
        active = [r for r in records if r.status == "active"]
        processed = [r for r in records if r.status == "processed"]

        tag_counts: Dict[str, int] = Counter()
        for r in records:
            for t in r.tags:
                tag_counts[t] += 1

        return InterpretabilityEngineStats(
            total_records=len(records),
            active_records=len(active),
            avg_score=sum(scores) / len(scores) if scores else 0,
            min_score=min(scores) if scores else 0,
            max_score=max(scores) if scores else 0,
            total_processed=len(processed),
            success_rate=len(processed) / len(records) if records else 0,
            tags_distribution=dict(tag_counts),
        )

    # ── Distribution Analysis ──

    def score_distribution(
        self, records: List[InterpretabilityEngineRecord], bins: int = 10
    ) -> List[Dict[str, Any]]:
        if not records:
            return []
        scores = [r.score for r in records]
        mn, mx = min(scores), max(scores)
        width = (mx - mn) / bins if mx > mn else 1.0
        buckets: List[int] = [0] * bins
        for s in scores:
            idx = min(int((s - mn) / width), bins - 1)
            buckets[idx] += 1
        return [
            {"bin": i, "low": round(mn + i * width, 3),
              "high": round(mn + (i + 1) * width, 3), "count": c}
            for i, c in enumerate(buckets)
        ]

    def percentile(self, records: List[InterpretabilityEngineRecord], p: float) -> float:
        scores = sorted(r.score for r in records)
        if not scores:
            return 0.0
        k = (len(scores) - 1) * (p / 100)
        f = math.floor(k)
        c = math.ceil(k)
        if f == c:
            return scores[int(k)]
        return scores[f] * (c - k) + scores[c] * (k - f)

    # ── Comparison ──

    def compare(
        self,
        group_a: List[InterpretabilityEngineRecord],
        group_b: List[InterpretabilityEngineRecord],
    ) -> Dict[str, Any]:
        stats_a = self.compute_stats(group_a)
        stats_b = self.compute_stats(group_b)
        return {
            "group_a": stats_a.to_dict(),
            "group_b": stats_b.to_dict(),
            "score_diff": round(stats_a.avg_score - stats_b.avg_score, 4),
            "count_diff": stats_a.total_records - stats_b.total_records,
            "winner": "a" if stats_a.avg_score > stats_b.avg_score else "b",
        }

    # ── Trend Detection ──

    def detect_trends(
        self, records: List[InterpretabilityEngineRecord], window: int = 5
    ) -> List[Dict[str, Any]]:
        sorted_recs = sorted(records, key=lambda r: r.created_at)
        if len(sorted_recs) < window:
            return []
        trends = []
        for i in range(window, len(sorted_recs)):
            window_scores = [r.score for r in sorted_recs[i - window : i]]
            avg = sum(window_scores) / window
            prev_avg = sum(r.score for r in sorted_recs[max(0, i - 2 * window) : i - window]) / max(window, 1)
            direction = "up" if avg > prev_avg * 1.05 else "down" if avg < prev_avg * 0.95 else "stable"
            trends.append({"index": i, "avg": round(avg, 4), "direction": direction})
        return trends

    # ── Outlier Detection ──

    def find_outliers(
        self, records: List[InterpretabilityEngineRecord], z_threshold: float = 2.0
    ) -> List[InterpretabilityEngineRecord]:
        if len(records) < 3:
            return []
        scores = [r.score for r in records]
        mean = sum(scores) / len(scores)
        variance = sum((s - mean) ** 2 for s in scores) / len(scores)
        std = math.sqrt(variance) if variance > 0 else 1.0
        return [r for r in records if abs(r.score - mean) / std > z_threshold]

    # ── Grouping ──

    def group_by_tag(
        self, records: List[InterpretabilityEngineRecord]
    ) -> Dict[str, List[InterpretabilityEngineRecord]]:
        groups: Dict[str, List[InterpretabilityEngineRecord]] = defaultdict(list)
        for r in records:
            for tag in r.tags:
                groups[tag].append(r)
        return dict(groups)

    def group_by_status(
        self, records: List[InterpretabilityEngineRecord]
    ) -> Dict[str, List[InterpretabilityEngineRecord]]:
        groups: Dict[str, List[InterpretabilityEngineRecord]] = defaultdict(list)
        for r in records:
            groups[r.status].append(r)
        return dict(groups)

    # ── Ranking ──

    def rank(
        self, records: List[InterpretabilityEngineRecord], top_k: int = 10
    ) -> List[Tuple[int, InterpretabilityEngineRecord]]:
        sorted_recs = sorted(records, key=lambda r: r.score, reverse=True)
        return [(i + 1, r) for i, r in enumerate(sorted_recs[:top_k])]

    def __repr__(self) -> str:
        return f"InterpretabilityEngineAnalyzer(history={len(self._history)})"
