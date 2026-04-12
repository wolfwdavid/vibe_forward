"""
Widget library for AI Dashboard Builder.

The :class:`WidgetLibrary` provides KPI cards, gauges, data tables,
sparklines, stat cards, alert indicators, text widgets, and counter
widgets.  Each widget renders to ASCII with configurable dimensions
and responds to theme settings.
"""

import uuid
import time
import math
from typing import Optional, List, Dict, Any, Tuple


class WidgetLibrary:
    """Create and render dashboard widgets.

    All widgets return a structured dict with ``id``, ``type``, ``config``,
    and an ``ascii`` key containing the ready-to-print rendering.

    Example::

        wl = WidgetLibrary()
        kpi = wl.kpi_card("Revenue", 125000, delta=12.5, prefix="$")
        print(kpi["ascii"])
    """

    WIDGET_TYPES: List[str] = [
        "kpi_card", "gauge", "data_table", "sparkline",
        "stat_card", "alert", "text", "counter",
    ]

    def __init__(self) -> None:
        self.id: str = uuid.uuid4().hex[:12]
        self.created_at: float = time.time()
        self._widgets: Dict[str, Dict[str, Any]] = {}
        self._theme_overrides: Dict[str, str] = {}

    # ------------------------------------------------------------------
    # Theme integration
    # ------------------------------------------------------------------

    def set_bar_chars(self, filled: str = "#", empty: str = ".") -> None:
        """Override the characters used for gauge/progress bars."""
        self._theme_overrides["bar_filled"] = filled
        self._theme_overrides["bar_empty"] = empty

    def set_sparkline_chars(self, chars: str = "_.-~^") -> None:
        """Override sparkline intensity characters (5 chars, low-to-high)."""
        self._theme_overrides["sparkline_chars"] = chars

    def _bar_filled(self) -> str:
        return self._theme_overrides.get("bar_filled", "#")

    def _bar_empty(self) -> str:
        return self._theme_overrides.get("bar_empty", ".")

    def _spark_chars(self) -> str:
        return self._theme_overrides.get("sparkline_chars", "_.-~^")

    # ------------------------------------------------------------------
    # KPI card
    # ------------------------------------------------------------------

    def kpi_card(
        self,
        label: str,
        value: float,
        delta: Optional[float] = None,
        prefix: str = "",
        suffix: str = "",
        width: int = 30,
    ) -> Dict[str, Any]:
        """Create a KPI card with value, optional delta, and trend arrow.

        Args:
            label: Metric name.
            value: Current numeric value.
            delta: Percentage change (positive = up, negative = down).
            prefix: Value prefix (e.g., ``$``).
            suffix: Value suffix (e.g., ``%``).
            width: Card width in characters.

        Returns:
            Widget dict with ``ascii`` rendering.
        """
        wid = uuid.uuid4().hex[:12]
        # Format value
        if abs(value) >= 1_000_000:
            val_str = f"{prefix}{value / 1_000_000:.1f}M{suffix}"
        elif abs(value) >= 1_000:
            val_str = f"{prefix}{value / 1_000:.1f}K{suffix}"
        else:
            val_str = f"{prefix}{value:.1f}{suffix}"

        # Delta / trend arrow
        if delta is not None:
            if delta > 0:
                arrow = f"  ^ +{delta:.1f}%"
            elif delta < 0:
                arrow = f"  v {delta:.1f}%"
            else:
                arrow = "  = 0.0%"
        else:
            arrow = ""

        # Render
        border = "+" + "-" * (width - 2) + "+"
        lines: List[str] = [border]
        lines.append("|" + label.center(width - 2) + "|")
        lines.append("|" + " " * (width - 2) + "|")
        combined = val_str + arrow
        lines.append("|" + combined.center(width - 2) + "|")
        lines.append("|" + " " * (width - 2) + "|")
        lines.append(border)

        widget = {
            "id": wid,
            "type": "kpi_card",
            "config": {
                "label": label, "value": value, "delta": delta,
                "prefix": prefix, "suffix": suffix,
            },
            "ascii": "\n".join(lines),
        }
        self._widgets[wid] = widget
        return widget

    # ------------------------------------------------------------------
    # Gauge
    # ------------------------------------------------------------------

    def gauge(
        self,
        label: str,
        value: float,
        min_val: float = 0.0,
        max_val: float = 100.0,
        thresholds: Optional[Dict[str, float]] = None,
        width: int = 40,
    ) -> Dict[str, Any]:
        """Create a gauge widget with ASCII progress bar and thresholds.

        Args:
            label: Gauge label.
            value: Current value.
            min_val: Minimum of the range.
            max_val: Maximum of the range.
            thresholds: ``{"warning": 60, "danger": 80}`` defines colour zones.
            width: Widget width.
        """
        wid = uuid.uuid4().hex[:12]
        thresholds = thresholds or {"warning": 60.0, "danger": 80.0}
        pct = max(0.0, min(1.0, (value - min_val) / (max_val - min_val)))
        bar_len = width - 10
        filled_len = int(pct * bar_len)
        filled = self._bar_filled()
        empty = self._bar_empty()

        # Zone label
        if pct * 100 >= thresholds.get("danger", 80):
            zone = "DANGER"
        elif pct * 100 >= thresholds.get("warning", 60):
            zone = "WARNING"
        else:
            zone = "OK"

        bar = filled * filled_len + empty * (bar_len - filled_len)
        bar_line = f"[{bar}] {pct * 100:5.1f}%"

        border = "+" + "-" * (width - 2) + "+"
        lines: List[str] = [border]
        lines.append("|" + f" {label} ({zone})".ljust(width - 2) + "|")
        lines.append("|" + bar_line.center(width - 2) + "|")
        lines.append(border)

        widget = {
            "id": wid,
            "type": "gauge",
            "config": {
                "label": label, "value": value, "min": min_val,
                "max": max_val, "thresholds": thresholds, "zone": zone,
            },
            "ascii": "\n".join(lines),
        }
        self._widgets[wid] = widget
        return widget

    # ------------------------------------------------------------------
    # Data table
    # ------------------------------------------------------------------

    def data_table(
        self,
        title: str,
        columns: List[str],
        rows: List[List[Any]],
        max_col_width: int = 15,
    ) -> Dict[str, Any]:
        """Create a formatted data table widget.

        Args:
            title: Table title.
            columns: Column header names.
            rows: List of row-value lists.
            max_col_width: Maximum width per column.
        """
        wid = uuid.uuid4().hex[:12]
        # Calculate column widths
        col_widths: List[int] = []
        for i, col in enumerate(columns):
            max_w = len(str(col))
            for row in rows:
                if i < len(row):
                    max_w = max(max_w, len(str(row[i])))
            col_widths.append(min(max_w, max_col_width))

        # Render
        def fmt_row(vals: List[Any]) -> str:
            parts: List[str] = []
            for i, v in enumerate(vals):
                w = col_widths[i] if i < len(col_widths) else max_col_width
                s = str(v)[:w].ljust(w)
                parts.append(s)
            return "| " + " | ".join(parts) + " |"

        total_w = sum(col_widths) + 3 * len(col_widths) + 1
        sep = "+" + "-" * (total_w - 2) + "+"

        lines: List[str] = [sep]
        lines.append("|" + title.center(total_w - 2) + "|")
        lines.append(sep)
        lines.append(fmt_row(columns))
        lines.append("|" + "-" * (total_w - 2) + "|")
        for row in rows:
            padded = list(row) + [""] * (len(columns) - len(row))
            lines.append(fmt_row(padded))
        lines.append(sep)

        widget = {
            "id": wid,
            "type": "data_table",
            "config": {"title": title, "columns": columns, "row_count": len(rows)},
            "ascii": "\n".join(lines),
        }
        self._widgets[wid] = widget
        return widget

    # ------------------------------------------------------------------
    # Sparkline
    # ------------------------------------------------------------------

    def sparkline(
        self,
        label: str,
        values: List[float],
        width: int = 40,
    ) -> Dict[str, Any]:
        """Create a mini inline sparkline chart.

        Uses a 5-character intensity palette to represent data trends
        within a single line.
        """
        wid = uuid.uuid4().hex[:12]
        chars = self._spark_chars()
        if not values:
            spark_str = ""
        else:
            lo, hi = min(values), max(values)
            rng = hi - lo if hi != lo else 1.0
            spark_str = ""
            for v in values:
                idx = int(((v - lo) / rng) * (len(chars) - 1))
                idx = max(0, min(idx, len(chars) - 1))
                spark_str += chars[idx]

        content = f" {label}: {spark_str} [{values[-1]:.0f}]" if values else f" {label}: (no data)"
        border = "+" + "-" * (width - 2) + "+"
        lines = [border, "|" + content.ljust(width - 2)[:width - 2] + "|", border]

        widget = {
            "id": wid,
            "type": "sparkline",
            "config": {"label": label, "point_count": len(values)},
            "ascii": "\n".join(lines),
        }
        self._widgets[wid] = widget
        return widget

    # ------------------------------------------------------------------
    # Stat card
    # ------------------------------------------------------------------

    def stat_card(
        self,
        label: str,
        value: Any,
        subtitle: str = "",
        width: int = 24,
    ) -> Dict[str, Any]:
        """Create a stat card (label + big number display)."""
        wid = uuid.uuid4().hex[:12]
        val_str = str(value)

        border = "+" + "-" * (width - 2) + "+"
        lines: List[str] = [border]
        lines.append("|" + label.center(width - 2) + "|")
        lines.append("|" + val_str.center(width - 2) + "|")
        if subtitle:
            lines.append("|" + subtitle.center(width - 2) + "|")
        lines.append(border)

        widget = {
            "id": wid,
            "type": "stat_card",
            "config": {"label": label, "value": value, "subtitle": subtitle},
            "ascii": "\n".join(lines),
        }
        self._widgets[wid] = widget
        return widget

    # ------------------------------------------------------------------
    # Alert widget
    # ------------------------------------------------------------------

    def alert(
        self,
        label: str,
        status: str = "ok",
        message: str = "",
        width: int = 40,
    ) -> Dict[str, Any]:
        """Create an alert / status indicator widget.

        *status* is one of ``"ok"``, ``"warning"``, ``"critical"``, ``"info"``.
        """
        wid = uuid.uuid4().hex[:12]
        icons = {"ok": "[OK]", "warning": "[!!]", "critical": "[XX]", "info": "[ii]"}
        icon = icons.get(status, "[??]")

        border = "+" + "-" * (width - 2) + "+"
        header = f" {icon} {label}: {status.upper()}"
        lines: List[str] = [border]
        lines.append("|" + header.ljust(width - 2)[:width - 2] + "|")
        if message:
            msg = f"   {message}"
            lines.append("|" + msg.ljust(width - 2)[:width - 2] + "|")
        lines.append(border)

        widget = {
            "id": wid,
            "type": "alert",
            "config": {"label": label, "status": status, "message": message},
            "ascii": "\n".join(lines),
        }
        self._widgets[wid] = widget
        return widget

    # ------------------------------------------------------------------
    # Text widget
    # ------------------------------------------------------------------

    def text_widget(
        self,
        content: str,
        title: str = "",
        width: int = 50,
    ) -> Dict[str, Any]:
        """Create a text/markdown-like widget.

        Long lines are wrapped to *width*.
        """
        wid = uuid.uuid4().hex[:12]
        inner_w = width - 4
        border = "+" + "-" * (width - 2) + "+"
        lines: List[str] = [border]
        if title:
            lines.append("|" + f" {title}".ljust(width - 2) + "|")
            lines.append("|" + ("-" * (width - 4)).center(width - 2) + "|")

        # Simple word-wrap
        words = content.split()
        current_line: List[str] = []
        current_len = 0
        for word in words:
            if current_len + len(word) + 1 > inner_w and current_line:
                text = " ".join(current_line)
                lines.append("|" + f"  {text}".ljust(width - 2)[:width - 2] + "|")
                current_line = [word]
                current_len = len(word)
            else:
                current_line.append(word)
                current_len += len(word) + 1
        if current_line:
            text = " ".join(current_line)
            lines.append("|" + f"  {text}".ljust(width - 2)[:width - 2] + "|")

        lines.append(border)

        widget = {
            "id": wid,
            "type": "text",
            "config": {"title": title, "content_length": len(content)},
            "ascii": "\n".join(lines),
        }
        self._widgets[wid] = widget
        return widget

    # ------------------------------------------------------------------
    # Counter widget
    # ------------------------------------------------------------------

    def counter(
        self,
        label: str,
        value: int,
        target: Optional[int] = None,
        width: int = 28,
    ) -> Dict[str, Any]:
        """Create a counter widget showing progress toward a target."""
        wid = uuid.uuid4().hex[:12]
        border = "+" + "-" * (width - 2) + "+"
        lines: List[str] = [border]
        lines.append("|" + label.center(width - 2) + "|")

        if target is not None:
            val_str = f"{value} / {target}"
            pct = value / target if target else 0
            bar_len = width - 6
            filled = int(pct * bar_len)
            bar = self._bar_filled() * filled + self._bar_empty() * (bar_len - filled)
            lines.append("|" + val_str.center(width - 2) + "|")
            lines.append("|" + f" [{bar}]".ljust(width - 2)[:width - 2] + "|")
        else:
            lines.append("|" + str(value).center(width - 2) + "|")

        lines.append(border)

        widget = {
            "id": wid,
            "type": "counter",
            "config": {"label": label, "value": value, "target": target},
            "ascii": "\n".join(lines),
        }
        self._widgets[wid] = widget
        return widget

    # ------------------------------------------------------------------
    # Listing / stats
    # ------------------------------------------------------------------

    def list_widgets(self) -> List[Dict[str, Any]]:
        """Return summary dicts for all created widgets."""
        return [
            {"id": w["id"], "type": w["type"], "config": w["config"]}
            for w in self._widgets.values()
        ]

    def get_widget(self, widget_id: str) -> Optional[Dict[str, Any]]:
        """Return a widget by its ID, or None."""
        return self._widgets.get(widget_id)

    def get_stats(self) -> Dict[str, Any]:
        """Return summary statistics about the widget library."""
        type_counts: Dict[str, int] = {}
        for w in self._widgets.values():
            t = w["type"]
            type_counts[t] = type_counts.get(t, 0) + 1
        return {
            "id": self.id,
            "total_widgets": len(self._widgets),
            "by_type": type_counts,
        }
