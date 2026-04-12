"""
Filter manager for AI Dashboard Builder.

The :class:`FilterManager` provides dashboard-level interactive filters:
dropdown (single/multi select), date range, numeric range, text search,
and toggle.  Supports filter cascading (filter A restricts filter B
options), cross-filtering (clicking a chart element filters the rest),
and full state management for serialisation/restoration.
"""

import uuid
import time
from typing import Optional, List, Dict, Any, Set, Tuple


# -----------------------------------------------------------------------
# Filter type constants
# -----------------------------------------------------------------------

FILTER_DROPDOWN_SINGLE = "dropdown_single"
FILTER_DROPDOWN_MULTI = "dropdown_multi"
FILTER_DATE_RANGE = "date_range"
FILTER_NUMERIC_RANGE = "numeric_range"
FILTER_TEXT_SEARCH = "text_search"
FILTER_TOGGLE = "toggle"

ALL_FILTER_TYPES: List[str] = [
    FILTER_DROPDOWN_SINGLE,
    FILTER_DROPDOWN_MULTI,
    FILTER_DATE_RANGE,
    FILTER_NUMERIC_RANGE,
    FILTER_TEXT_SEARCH,
    FILTER_TOGGLE,
]


class _Filter:
    """Internal representation of a single dashboard filter."""

    def __init__(
        self,
        filter_id: str,
        name: str,
        filter_type: str,
        field: str,
        options: Optional[List[Any]] = None,
        default: Any = None,
        label: str = "",
    ) -> None:
        self.id: str = filter_id
        self.name: str = name
        self.filter_type: str = filter_type
        self.field: str = field
        self.options: List[Any] = list(options) if options else []
        self.label: str = label or name.replace("_", " ").title()
        self.value: Any = default
        self.default: Any = default
        self.enabled: bool = True
        self.cascade_targets: List[str] = []
        self.created_at: float = time.time()

    def reset(self) -> None:
        """Reset filter to its default value."""
        self.value = self.default

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "type": self.filter_type,
            "field": self.field,
            "label": self.label,
            "value": self.value,
            "default": self.default,
            "options": self.options,
            "enabled": self.enabled,
            "cascade_targets": self.cascade_targets,
        }


class FilterManager:
    """Manage interactive dashboard-level filters.

    Provides creation, value setting, cascading propagation, cross-filter
    handling, state export/import, and rendering helpers.

    Example::

        fm = FilterManager()
        fm.add_dropdown("region", field="region",
                        options=["North", "South", "East", "West"])
        fm.set_value("region", "North")
        active = fm.get_active_filter_values()
    """

    FILTER_TYPES: List[str] = ALL_FILTER_TYPES

    def __init__(self) -> None:
        self.id: str = uuid.uuid4().hex[:12]
        self.created_at: float = time.time()
        self._filters: Dict[str, _Filter] = {}
        self._order: List[str] = []
        self._cascade_rules: Dict[str, List[str]] = {}
        self._cross_filter_source: Optional[str] = None
        self._cross_filter_value: Any = None

    # ------------------------------------------------------------------
    # Filter creation
    # ------------------------------------------------------------------

    def add_dropdown(
        self,
        name: str,
        field: str,
        options: List[Any],
        multi: bool = False,
        default: Any = None,
        label: str = "",
    ) -> Dict[str, Any]:
        """Add a dropdown filter (single or multi select).

        Args:
            name: Unique filter name.
            field: Data source field this filter targets.
            options: Allowed values.
            multi: If True, allows multiple selection.
            default: Initial value (or list of values if multi).
            label: Display label.

        Returns:
            Filter summary dict.
        """
        ftype = FILTER_DROPDOWN_MULTI if multi else FILTER_DROPDOWN_SINGLE
        if default is None:
            default = [] if multi else (options[0] if options else None)
        filt = _Filter(
            filter_id=uuid.uuid4().hex[:12],
            name=name,
            filter_type=ftype,
            field=field,
            options=options,
            default=default,
            label=label,
        )
        self._filters[name] = filt
        if name not in self._order:
            self._order.append(name)
        return filt.to_dict()

    def add_date_range(
        self,
        name: str,
        field: str,
        start: str = "",
        end: str = "",
        label: str = "",
    ) -> Dict[str, Any]:
        """Add a date-range filter.

        *start* and *end* are ISO-format date strings.
        """
        filt = _Filter(
            filter_id=uuid.uuid4().hex[:12],
            name=name,
            filter_type=FILTER_DATE_RANGE,
            field=field,
            default={"start": start, "end": end},
            label=label,
        )
        filt.value = {"start": start, "end": end}
        self._filters[name] = filt
        if name not in self._order:
            self._order.append(name)
        return filt.to_dict()

    def add_numeric_range(
        self,
        name: str,
        field: str,
        low: float = 0.0,
        high: float = 100.0,
        step: float = 1.0,
        label: str = "",
    ) -> Dict[str, Any]:
        """Add a numeric range slider filter."""
        filt = _Filter(
            filter_id=uuid.uuid4().hex[:12],
            name=name,
            filter_type=FILTER_NUMERIC_RANGE,
            field=field,
            default={"low": low, "high": high, "step": step},
            label=label,
        )
        filt.value = {"low": low, "high": high}
        self._filters[name] = filt
        if name not in self._order:
            self._order.append(name)
        return filt.to_dict()

    def add_text_search(
        self,
        name: str,
        field: str,
        placeholder: str = "Search...",
        label: str = "",
    ) -> Dict[str, Any]:
        """Add a free-text search filter."""
        filt = _Filter(
            filter_id=uuid.uuid4().hex[:12],
            name=name,
            filter_type=FILTER_TEXT_SEARCH,
            field=field,
            default="",
            label=label,
        )
        filt.value = ""
        filt.options = [placeholder]
        self._filters[name] = filt
        if name not in self._order:
            self._order.append(name)
        return filt.to_dict()

    def add_toggle(
        self,
        name: str,
        field: str,
        on_value: Any = True,
        off_value: Any = False,
        default_on: bool = False,
        label: str = "",
    ) -> Dict[str, Any]:
        """Add a boolean toggle filter."""
        filt = _Filter(
            filter_id=uuid.uuid4().hex[:12],
            name=name,
            filter_type=FILTER_TOGGLE,
            field=field,
            default=on_value if default_on else off_value,
            label=label,
        )
        filt.value = filt.default
        filt.options = [on_value, off_value]
        self._filters[name] = filt
        if name not in self._order:
            self._order.append(name)
        return filt.to_dict()

    # ------------------------------------------------------------------
    # Value management
    # ------------------------------------------------------------------

    def set_value(self, name: str, value: Any) -> Dict[str, Any]:
        """Set the current value of a filter and trigger cascades."""
        filt = self._get(name)
        filt.value = value
        cascaded = self._propagate_cascade(name)
        return {
            "filter": name,
            "value": value,
            "cascaded_to": cascaded,
        }

    def get_value(self, name: str) -> Any:
        """Return the current value of a filter."""
        return self._get(name).value

    def reset_filter(self, name: str) -> None:
        """Reset a single filter to its default value."""
        self._get(name).reset()

    def reset_all(self) -> None:
        """Reset every filter to its default value."""
        for filt in self._filters.values():
            filt.reset()
        self._cross_filter_source = None
        self._cross_filter_value = None

    def get_active_filter_values(self) -> Dict[str, Any]:
        """Return ``{field: value}`` for all enabled, non-default filters.

        This dict is suitable for passing to :meth:`DataSourceManager.set_active_filters`.
        """
        result: Dict[str, Any] = {}
        for filt in self._filters.values():
            if not filt.enabled:
                continue
            if filt.value == filt.default:
                continue
            if filt.filter_type == FILTER_TEXT_SEARCH and not filt.value:
                continue
            result[filt.field] = filt.value
        # Include cross-filter if active
        if self._cross_filter_source and self._cross_filter_value is not None:
            src = self._filters.get(self._cross_filter_source)
            if src:
                result[src.field] = self._cross_filter_value
        return result

    # ------------------------------------------------------------------
    # Cascading
    # ------------------------------------------------------------------

    def add_cascade(self, source_filter: str, target_filter: str) -> None:
        """Register a cascade: when *source_filter* changes, *target_filter*
        options should be recalculated (cleared in this implementation)."""
        self._get(source_filter)
        self._get(target_filter)
        self._cascade_rules.setdefault(source_filter, [])
        if target_filter not in self._cascade_rules[source_filter]:
            self._cascade_rules[source_filter].append(target_filter)
        self._filters[source_filter].cascade_targets = list(
            self._cascade_rules[source_filter]
        )

    def _propagate_cascade(self, source: str) -> List[str]:
        """Reset cascaded filters when *source* changes."""
        targets = self._cascade_rules.get(source, [])
        cascaded: List[str] = []
        for t in targets:
            filt = self._filters.get(t)
            if filt:
                filt.reset()
                cascaded.append(t)
                # Recursive cascade
                cascaded.extend(self._propagate_cascade(t))
        return cascaded

    # ------------------------------------------------------------------
    # Cross-filtering
    # ------------------------------------------------------------------

    def set_cross_filter(self, source_filter: str, value: Any) -> Dict[str, Any]:
        """Set a cross-filter from a chart interaction.

        When a user clicks a chart element bound to *source_filter*,
        the *value* propagates as an additional filter to all other
        components.
        """
        self._get(source_filter)
        self._cross_filter_source = source_filter
        self._cross_filter_value = value
        return {
            "cross_filter": source_filter,
            "value": value,
        }

    def clear_cross_filter(self) -> None:
        """Clear any active cross-filter."""
        self._cross_filter_source = None
        self._cross_filter_value = None

    # ------------------------------------------------------------------
    # State import / export
    # ------------------------------------------------------------------

    def export_state(self) -> Dict[str, Any]:
        """Export the full filter state for serialisation."""
        return {
            "filters": {n: f.to_dict() for n, f in self._filters.items()},
            "order": list(self._order),
            "cascade_rules": dict(self._cascade_rules),
            "cross_filter": {
                "source": self._cross_filter_source,
                "value": self._cross_filter_value,
            },
        }

    def import_state(self, state: Dict[str, Any]) -> None:
        """Restore filter values from a previously exported state."""
        saved_filters = state.get("filters", {})
        for name, fdata in saved_filters.items():
            if name in self._filters:
                self._filters[name].value = fdata.get("value")

    # ------------------------------------------------------------------
    # Rendering helper
    # ------------------------------------------------------------------

    def render_ascii(self, width: int = 60) -> str:
        """Return an ASCII representation of the filter bar."""
        lines: List[str] = []
        border = "+" + "-" * (width - 2) + "+"
        lines.append(border)
        lines.append("|" + " DASHBOARD FILTERS".ljust(width - 2) + "|")
        lines.append(border)
        for name in self._order:
            filt = self._filters[name]
            status = "ON" if filt.enabled else "OFF"
            val_str = str(filt.value)
            if len(val_str) > width - 30:
                val_str = val_str[: width - 33] + "..."
            label = filt.label[:20].ljust(20)
            content = f" [{status}] {label} = {val_str}"
            content = content[: width - 2].ljust(width - 2)
            lines.append("|" + content + "|")
        lines.append(border)
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Listing / stats
    # ------------------------------------------------------------------

    def list_filters(self) -> List[Dict[str, Any]]:
        """Return summary dicts for every registered filter."""
        return [self._filters[n].to_dict() for n in self._order]

    def get_stats(self) -> Dict[str, Any]:
        """Return summary statistics about the filter manager."""
        active = sum(
            1 for f in self._filters.values()
            if f.enabled and f.value != f.default
        )
        return {
            "id": self.id,
            "total_filters": len(self._filters),
            "active_filters": active,
            "cascade_rules": sum(len(v) for v in self._cascade_rules.values()),
            "cross_filter_active": self._cross_filter_source is not None,
        }

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _get(self, name: str) -> _Filter:
        if name not in self._filters:
            raise KeyError(f"Filter '{name}' not found")
        return self._filters[name]
