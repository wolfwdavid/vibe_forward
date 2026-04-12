"""
Data models for Mechanistic Interpretability.
"""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


def _uid() -> str:
    return uuid.uuid4().hex[:12]


def _ts() -> float:
    return time.time()


@dataclass
class InterpretabilityEngineConfig:
    """Configuration for InterpretabilityEngine."""

    name: str = "default"
    max_items: int = 10000
    batch_size: int = 64
    timeout_seconds: float = 30.0
    retry_count: int = 3
    confidence_threshold: float = 0.7
    enable_cache: bool = True
    custom: Dict[str, Any] = field(default_factory=dict)

    def validate(self) -> List[str]:
        errors = []
        if self.batch_size < 1:
            errors.append("batch_size must be >= 1")
        if self.timeout_seconds <= 0:
            errors.append("timeout_seconds must be positive")
        if not 0 <= self.confidence_threshold <= 1:
            errors.append("confidence_threshold must be in [0, 1]")
        return errors


@dataclass
class InterpretabilityEngineRecord:
    """Single record in the interp results collection."""

    record_id: str = field(default_factory=_uid)
    created_at: float = field(default_factory=_ts)
    updated_at: float = field(default_factory=_ts)
    source: str = ""
    data: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    score: float = 0.0
    status: str = "active"
    metadata: Dict[str, Any] = field(default_factory=dict)

    def age_seconds(self) -> float:
        return time.time() - self.created_at

    def update(self, **kwargs: Any) -> None:
        for k, v in kwargs.items():
            if hasattr(self, k):
                setattr(self, k, v)
        self.updated_at = _ts()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "record_id": self.record_id,
            "created_at": self.created_at,
            "source": self.source,
            "data": self.data,
            "tags": self.tags,
            "score": self.score,
            "status": self.status,
        }


@dataclass
class InterpretabilityEngineResult:
    """Result of a InterpretabilityEngine operation."""

    result_id: str = field(default_factory=_uid)
    timestamp: float = field(default_factory=_ts)
    status: str = "pending"
    records: List[InterpretabilityEngineRecord] = field(default_factory=list)
    summary: str = ""
    score: float = 0.0
    processing_time_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)

    @property
    def success(self) -> bool:
        return self.status == "success" and not self.errors

    @property
    def record_count(self) -> int:
        return len(self.records)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "result_id": self.result_id,
            "status": self.status,
            "record_count": self.record_count,
            "summary": self.summary,
            "score": self.score,
            "processing_time_ms": self.processing_time_ms,
            "errors": self.errors,
        }


@dataclass
class InterpretabilityEngineStats:
    """Aggregate statistics for interp results."""

    total_records: int = 0
    active_records: int = 0
    avg_score: float = 0.0
    min_score: float = 0.0
    max_score: float = 0.0
    total_processed: int = 0
    success_rate: float = 0.0
    avg_processing_ms: float = 0.0
    tags_distribution: Dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_records": self.total_records,
            "active_records": self.active_records,
            "avg_score": round(self.avg_score, 4),
            "min_score": round(self.min_score, 4),
            "max_score": round(self.max_score, 4),
            "success_rate": round(self.success_rate, 4),
            "avg_processing_ms": round(self.avg_processing_ms, 2),
        }
