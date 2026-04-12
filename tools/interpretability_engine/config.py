"""
Configuration management for Mechanistic Interpretability.
"""

from __future__ import annotations

import copy
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class InterpretabilityEngineSettings:
    """
    Manages configuration with defaults, overrides, and validation.
    """

    # Core settings
    name: str = "default"
    version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"

    # Processing
    max_workers: int = 4
    batch_size: int = 64
    timeout_seconds: float = 30.0
    retry_count: int = 3
    retry_delay_seconds: float = 1.0

    # Quality
    confidence_threshold: float = 0.7
    min_score: float = 0.0
    max_results: int = 1000

    # Storage
    enable_cache: bool = True
    cache_ttl_seconds: int = 3600
    storage_backend: str = "memory"

    # Feature flags
    features: Dict[str, bool] = field(default_factory=lambda: {
        "batch_processing": True,
        "caching": True,
        "validation": True,
        "analytics": True,
    })

    # Custom overrides
    overrides: Dict[str, Any] = field(default_factory=dict)

    def get(self, key: str, default: Any = None) -> Any:
        if key in self.overrides:
            return self.overrides[key]
        return getattr(self, key, default)

    def set(self, key: str, value: Any) -> None:
        if hasattr(self, key):
            setattr(self, key, value)
        else:
            self.overrides[key] = value

    def is_feature_enabled(self, feature: str) -> bool:
        return self.features.get(feature, False)

    def merge(self, other: Dict[str, Any]) -> InterpretabilityEngineSettings:
        merged = copy.deepcopy(self)
        for k, v in other.items():
            if hasattr(merged, k):
                setattr(merged, k, v)
            else:
                merged.overrides[k] = v
        return merged

    def validate(self) -> List[str]:
        errors = []
        if self.max_workers < 1:
            errors.append("max_workers must be >= 1")
        if self.batch_size < 1:
            errors.append("batch_size must be >= 1")
        if self.timeout_seconds <= 0:
            errors.append("timeout must be positive")
        if not 0 <= self.confidence_threshold <= 1:
            errors.append("confidence_threshold must be in [0, 1]")
        if self.log_level not in ("DEBUG", "INFO", "WARNING", "ERROR"):
            errors.append("invalid log_level")
        return errors

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> InterpretabilityEngineSettings:
        known = {f.name for f in cls.__dataclass_fields__.values()}
        init_kwargs = {k: v for k, v in data.items() if k in known}
        extra = {k: v for k, v in data.items() if k not in known}
        settings = cls(**init_kwargs)
        settings.overrides.update(extra)
        return settings

    def __repr__(self) -> str:
        return f"InterpretabilityEngineSettings(name={self.name!r}, version={self.version!r})"
