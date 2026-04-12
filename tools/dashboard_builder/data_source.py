"""
Data source manager for AI Dashboard Builder.

The :class:`DataSourceManager` provides the data-binding layer between
raw data (in-memory dicts/lists) and the charts/widgets that visualise it.
Supports registration of named data sources, field-level aggregation,
computed fields, TTL-based caching, and filter propagation so that
dashboard-level filters automatically restrict downstream queries.
"""

import uuid
import time
import math
from typing import Optional, List, Dict, Any, Callable, Set, Tuple

import numpy as np


class _CacheEntry:
    """Internal container for a cached query result."""

    __slots__ = ("data", "created_at", "ttl")

    def __init__(self, data: Any, ttl: float) -> None:
        self.data = data
        self.created_at: float = time.time()
        self.ttl: float = ttl

    def is_valid(self) -> bool:
        if self.ttl <= 0:
            return True  # immortal
        return (time.time() - self.created_at) < self.ttl


class DataSourceManager:
    """Manage named data sources for dashboard consumption.

    A *data source* is simply a named collection of rows (list of dicts).
    Widgets and charts reference sources by name and optionally specify
    field mappings.

    Example::

        dsm = DataSourceManager()
        dsm.register("sales", [
            {"month": "Jan", "revenue": 1200, "cost": 800},
            {"month": "Feb", "revenue": 1500, "cost": 900},
        ])
        dsm.add_computed_field("sales", "profit", lambda r: r["revenue"] - r["cost"])
        rows = dsm.query("sales", fields=["month", "profit"])
    """

    AGGREGATIONS: List[str] = ["sum", "mean", "min", "max", "count", "median"]

    def __init__(self, default_ttl: float = 60.0) -> None:
        self.id: str = uuid.uuid4().hex[:12]
        self.created_at: float = time.time()

        self._sources: Dict[str, List[Dict[str, Any]]] = {}
        self._metadata: Dict[str, Dict[str, Any]] = {}
        self._computed: Dict[str, Dict[str, Callable]] = {}
        self._cache: Dict[str, _CacheEntry] = {}
        self._default_ttl: float = default_ttl
        self._active_filters: Dict[str, Any] = {}
        self._refresh_count: int = 0

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register(
        self,
        name: str,
        rows: List[Dict[str, Any]],
        description: str = "",
    ) -> Dict[str, Any]:
        """Register a new named data source.

        Args:
            name: Unique identifier for the source.
            rows: List of row dicts.
            description: Optional human-readable description.

        Returns:
            Summary dict with *source*, *row_count*, and *fields*.
        """
        self._sources[name] = [dict(r) for r in rows]
        fields = list(rows[0].keys()) if rows else []
        self._metadata[name] = {
            "description": description,
            "fields": fields,
            "registered_at": time.time(),
        }
        self._computed.setdefault(name, {})
        self._invalidate_cache(name)
        return {
            "source": name,
            "row_count": len(rows),
            "fields": fields,
        }

    def update_rows(
        self, name: str, rows: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Replace all rows in an existing source (simulates refresh)."""
        if name not in self._sources:
            raise KeyError(f"Data source '{name}' not registered")
        self._sources[name] = [dict(r) for r in rows]
        self._invalidate_cache(name)
        self._refresh_count += 1
        return {"source": name, "row_count": len(rows), "refreshed": True}

    # ------------------------------------------------------------------
    # Computed fields
    # ------------------------------------------------------------------

    def add_computed_field(
        self, source: str, field_name: str, fn: Callable[[Dict], Any]
    ) -> Dict[str, Any]:
        """Add a computed (virtual) field to a data source.

        The *fn* callable receives a row dict and must return the value
        for that row.  Computed fields are materialised lazily during
        :meth:`query`.
        """
        if source not in self._sources:
            raise KeyError(f"Data source '{source}' not registered")
        self._computed[source][field_name] = fn
        self._invalidate_cache(source)
        return {"source": source, "computed_field": field_name}

    # ------------------------------------------------------------------
    # Querying
    # ------------------------------------------------------------------

    def query(
        self,
        source: str,
        fields: Optional[List[str]] = None,
        filters: Optional[Dict[str, Any]] = None,
        sort_by: Optional[str] = None,
        ascending: bool = True,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Query a data source with optional field selection & filtering.

        Applies active dashboard-level filters, then any per-query filters
        on top.  Computed fields are materialised before filtering so they
        can participate in filter expressions.
        """
        if source not in self._sources:
            raise KeyError(f"Data source '{source}' not registered")

        cache_key = f"{source}:{fields}:{filters}:{sort_by}:{ascending}:{limit}"
        cached = self._cache.get(cache_key)
        if cached and cached.is_valid():
            return cached.data

        # Materialise computed fields
        rows = self._materialise(source)

        # Apply dashboard-level filters first
        rows = self._apply_filters(rows, self._active_filters)

        # Apply per-query filters
        if filters:
            rows = self._apply_filters(rows, filters)

        # Sort
        if sort_by and rows:
            try:
                rows.sort(key=lambda r: r.get(sort_by, 0), reverse=not ascending)
            except TypeError:
                pass

        # Limit
        if limit and limit > 0:
            rows = rows[:limit]

        # Project fields
        if fields:
            rows = [{k: r.get(k) for k in fields} for r in rows]

        self._cache[cache_key] = _CacheEntry(rows, self._default_ttl)
        return rows

    def aggregate(
        self,
        source: str,
        field: str,
        operation: str = "sum",
        group_by: Optional[str] = None,
    ) -> Any:
        """Run an aggregation on a field.

        If *group_by* is given, returns a dict mapping group keys to
        aggregated values; otherwise returns a single scalar.
        """
        if operation not in self.AGGREGATIONS:
            raise ValueError(
                f"Unknown aggregation '{operation}'. Use: {self.AGGREGATIONS}"
            )

        rows = self.query(source)

        if group_by:
            groups: Dict[Any, List[float]] = {}
            for r in rows:
                gk = r.get(group_by, "unknown")
                groups.setdefault(gk, []).append(float(r.get(field, 0)))
            return {k: self._agg(v, operation) for k, v in groups.items()}

        values = [float(r.get(field, 0)) for r in rows]
        return self._agg(values, operation)

    # ------------------------------------------------------------------
    # Filter propagation
    # ------------------------------------------------------------------

    def set_active_filters(self, filters: Dict[str, Any]) -> None:
        """Set dashboard-level filters that apply to all queries."""
        self._active_filters = dict(filters)
        self._cache.clear()

    def clear_active_filters(self) -> None:
        """Remove all dashboard-level filters."""
        self._active_filters = {}
        self._cache.clear()

    # ------------------------------------------------------------------
    # Inspection
    # ------------------------------------------------------------------

    def list_sources(self) -> List[Dict[str, Any]]:
        """Return metadata for every registered source."""
        result: List[Dict[str, Any]] = []
        for name, meta in self._metadata.items():
            computed_fields = list(self._computed.get(name, {}).keys())
            result.append({
                "name": name,
                "row_count": len(self._sources[name]),
                "fields": meta["fields"],
                "computed_fields": computed_fields,
                "description": meta["description"],
            })
        return result

    def get_field_values(self, source: str, field: str) -> List[Any]:
        """Return distinct values for a field (useful for filter options)."""
        rows = self.query(source)
        seen: Set[Any] = set()
        result: List[Any] = []
        for r in rows:
            v = r.get(field)
            hashable = v if not isinstance(v, (list, dict)) else str(v)
            if hashable not in seen:
                seen.add(hashable)
                result.append(v)
        return result

    def get_stats(self) -> Dict[str, Any]:
        """Return summary statistics about the data source layer."""
        return {
            "id": self.id,
            "source_count": len(self._sources),
            "total_rows": sum(len(v) for v in self._sources.values()),
            "cache_entries": len(self._cache),
            "active_filters": len(self._active_filters),
            "refresh_count": self._refresh_count,
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _materialise(self, source: str) -> List[Dict[str, Any]]:
        """Return rows with computed fields merged in."""
        computed_fns = self._computed.get(source, {})
        result: List[Dict[str, Any]] = []
        for row in self._sources[source]:
            r = dict(row)
            for fname, fn in computed_fns.items():
                try:
                    r[fname] = fn(row)
                except Exception:
                    r[fname] = None
            result.append(r)
        return result

    @staticmethod
    def _apply_filters(
        rows: List[Dict[str, Any]], filters: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Filter rows by exact-match or membership."""
        if not filters:
            return rows
        result: List[Dict[str, Any]] = []
        for r in rows:
            match = True
            for key, expected in filters.items():
                val = r.get(key)
                if isinstance(expected, (list, tuple, set)):
                    if val not in expected:
                        match = False
                        break
                else:
                    if val != expected:
                        match = False
                        break
            if match:
                result.append(r)
        return result

    @staticmethod
    def _agg(values: List[float], op: str) -> float:
        """Compute a single aggregation over a list of floats."""
        if not values:
            return 0.0
        arr = np.array(values, dtype=float)
        if op == "sum":
            return float(np.sum(arr))
        if op == "mean":
            return float(np.mean(arr))
        if op == "min":
            return float(np.min(arr))
        if op == "max":
            return float(np.max(arr))
        if op == "count":
            return float(len(arr))
        if op == "median":
            return float(np.median(arr))
        return 0.0

    def _invalidate_cache(self, source: str) -> None:
        """Remove cache entries related to *source*."""
        to_remove = [k for k in self._cache if k.startswith(f"{source}:")]
        for k in to_remove:
            del self._cache[k]
