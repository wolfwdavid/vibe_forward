"""
Chart engine for AI Dashboard Builder.

The :class:`ChartEngine` renders data as ASCII art charts.  Supported
types: horizontal bar, vertical bar, line chart, pie chart (text-based),
scatter plot, stacked bar, heatmap (character intensity), area chart, and
histogram.  All charts include configurable title, axis labels, legend,
and size.  Uses numpy for data processing.
"""

import uuid
import time
import math
from typing import Optional, List, Dict, Any, Tuple

import numpy as np


class ChartEngine:
    """Create and render ASCII-based charts for dashboard embedding.

    Every ``create_*`` method returns a dict with ``id``, ``type``,
    ``config``, and ``ascii`` (the rendered string).

    Example::

        ce = ChartEngine()
        chart = ce.create_bar_chart(
            "Sales by Region",
            categories=["North", "South", "East", "West"],
            values=[120, 95, 150, 80],
        )
        print(chart["ascii"])
    """

    CHART_TYPES: List[str] = [
        "bar_horizontal", "bar_vertical", "line", "pie",
        "scatter", "stacked_bar", "heatmap", "area", "histogram",
    ]

    def __init__(self) -> None:
        self.id: str = uuid.uuid4().hex[:12]
        self.created_at: float = time.time()
        self._charts: Dict[str, Dict[str, Any]] = {}
        self._palette: List[str] = ["#", "*", "+", "o", "~", "@", "=", "%"]
        self._fill_char: str = "#"

    # ------------------------------------------------------------------
    # Theme integration
    # ------------------------------------------------------------------

    def set_palette(self, palette: List[str]) -> None:
        """Set the character palette used for multi-series charts."""
        self._palette = list(palette)

    def set_fill_char(self, char: str) -> None:
        """Set the default bar / fill character."""
        self._fill_char = char[0] if char else "#"

    # ------------------------------------------------------------------
    # Horizontal bar chart
    # ------------------------------------------------------------------

    def create_bar_chart(
        self,
        title: str,
        categories: List[str],
        values: List[float],
        width: int = 50,
        height: Optional[int] = None,
        x_label: str = "Value",
        y_label: str = "",
        show_legend: bool = True,
    ) -> Dict[str, Any]:
        """Create a horizontal bar chart.

        Each category gets a horizontal bar whose length is proportional
        to its value relative to the maximum.
        """
        cid = uuid.uuid4().hex[:12]
        arr = np.array(values, dtype=float)
        max_val = float(np.max(arr)) if len(arr) > 0 else 1.0
        max_val = max(max_val, 0.001)
        label_w = max(len(str(c)) for c in categories) if categories else 5
        bar_area = width - label_w - 12

        lines: List[str] = []
        border = "+" + "-" * (width - 2) + "+"
        lines.append(border)
        lines.append("|" + title.center(width - 2) + "|")
        lines.append(border)

        for i, (cat, val) in enumerate(zip(categories, values)):
            bar_len = int((val / max_val) * bar_area)
            ch = self._palette[i % len(self._palette)]
            bar = ch * bar_len
            lbl = str(cat).rjust(label_w)
            row = f"| {lbl} |{bar.ljust(bar_area)}| {val:>7.1f} |"
            row = row[:width - 1] + "|"
            lines.append(row)

        lines.append(border)

        # X-axis label
        if x_label:
            lines.append(f"  {' ' * label_w} {x_label}")

        # Legend
        if show_legend and categories:
            legend_parts = [
                f" {self._palette[i % len(self._palette)]}={cat}"
                for i, cat in enumerate(categories)
            ]
            legend_line = "  Legend:" + "".join(legend_parts)
            lines.append(legend_line[:width])

        chart = {
            "id": cid,
            "type": "bar_horizontal",
            "config": {
                "title": title, "categories": categories,
                "values": values, "width": width,
            },
            "ascii": "\n".join(lines),
        }
        self._charts[cid] = chart
        return chart

    # ------------------------------------------------------------------
    # Vertical bar chart
    # ------------------------------------------------------------------

    def create_vertical_bar_chart(
        self,
        title: str,
        categories: List[str],
        values: List[float],
        width: int = 50,
        height: int = 12,
        y_label: str = "Value",
        show_legend: bool = True,
    ) -> Dict[str, Any]:
        """Create a vertical bar chart.

        Bars grow upward from a baseline.  Height determines the number
        of ASCII rows available for bars.
        """
        cid = uuid.uuid4().hex[:12]
        arr = np.array(values, dtype=float)
        max_val = float(np.max(arr)) if len(arr) > 0 else 1.0
        max_val = max(max_val, 0.001)
        n = len(categories)
        bar_w = max(1, (width - 8) // max(n, 1))

        lines: List[str] = []
        border = "+" + "-" * (width - 2) + "+"
        lines.append(border)
        lines.append("|" + title.center(width - 2) + "|")
        lines.append(border)

        # Build vertical bars row by row
        for row_idx in range(height, 0, -1):
            threshold = (row_idx / height) * max_val
            row_chars: List[str] = []
            for i, val in enumerate(values):
                ch = self._palette[i % len(self._palette)]
                if val >= threshold:
                    row_chars.append(ch * bar_w)
                else:
                    row_chars.append(" " * bar_w)

            y_tick = f"{threshold:>6.0f}"
            row_str = f" {y_tick}|" + " ".join(row_chars)
            lines.append(row_str[:width])

        # Baseline
        baseline = "      +" + "-" * (n * (bar_w + 1))
        lines.append(baseline[:width])

        # Category labels
        cat_line = "       " + "".join(
            str(c)[:bar_w].center(bar_w + 1) for c in categories
        )
        lines.append(cat_line[:width])

        if y_label:
            lines.append(f"  {y_label}")

        if show_legend:
            legend_parts = [
                f" {self._palette[i % len(self._palette)]}={c}"
                for i, c in enumerate(categories)
            ]
            lines.append("  Legend:" + "".join(legend_parts)[:width - 10])

        chart = {
            "id": cid,
            "type": "bar_vertical",
            "config": {
                "title": title, "categories": categories,
                "values": values, "height": height,
            },
            "ascii": "\n".join(lines),
        }
        self._charts[cid] = chart
        return chart

    # ------------------------------------------------------------------
    # Line chart
    # ------------------------------------------------------------------

    def create_line_chart(
        self,
        title: str,
        x_values: List[Any],
        y_series: Dict[str, List[float]],
        width: int = 60,
        height: int = 15,
        x_label: str = "X",
        y_label: str = "Y",
    ) -> Dict[str, Any]:
        """Create a line chart with one or more series.

        Args:
            x_values: X-axis tick labels.
            y_series: ``{"Series A": [1,2,3], "Series B": [3,2,1]}``
        """
        cid = uuid.uuid4().hex[:12]
        all_vals: List[float] = []
        for s in y_series.values():
            all_vals.extend(s)
        if not all_vals:
            all_vals = [0.0]
        y_min, y_max = min(all_vals), max(all_vals)
        y_range = y_max - y_min if y_max != y_min else 1.0

        plot_w = width - 10
        plot_h = height

        # Build empty canvas
        canvas: List[List[str]] = [
            [" "] * plot_w for _ in range(plot_h)
        ]

        series_names = list(y_series.keys())
        for s_idx, (sname, svals) in enumerate(y_series.items()):
            ch = self._palette[s_idx % len(self._palette)]
            n = len(svals)
            for i in range(n):
                x_pos = int((i / max(n - 1, 1)) * (plot_w - 1))
                y_pos = int(((svals[i] - y_min) / y_range) * (plot_h - 1))
                y_pos = plot_h - 1 - y_pos  # flip
                if 0 <= y_pos < plot_h and 0 <= x_pos < plot_w:
                    canvas[y_pos][x_pos] = ch
                # Connect with line
                if i > 0:
                    x0 = int(((i - 1) / max(n - 1, 1)) * (plot_w - 1))
                    y0_raw = int(((svals[i - 1] - y_min) / y_range) * (plot_h - 1))
                    y0 = plot_h - 1 - y0_raw
                    y1 = y_pos
                    steps = max(abs(x_pos - x0), abs(y1 - y0), 1)
                    for s in range(1, steps):
                        ix = x0 + int((x_pos - x0) * s / steps)
                        iy = y0 + int((y1 - y0) * s / steps)
                        if 0 <= iy < plot_h and 0 <= ix < plot_w:
                            if canvas[iy][ix] == " ":
                                canvas[iy][ix] = ch

        lines: List[str] = []
        border = "+" + "-" * (width - 2) + "+"
        lines.append(border)
        lines.append("|" + title.center(width - 2) + "|")
        lines.append(border)

        for r_idx, row in enumerate(canvas):
            y_tick_val = y_max - (r_idx / max(plot_h - 1, 1)) * y_range
            y_tick = f"{y_tick_val:>7.1f}"
            lines.append(f"{y_tick}|" + "".join(row))

        # X-axis
        x_axis = " " * 8 + "+" + "-" * plot_w
        lines.append(x_axis)
        if x_values:
            step = max(1, len(x_values) // min(8, len(x_values)))
            ticks = " " * 9
            for i in range(0, len(x_values), step):
                pos = int((i / max(len(x_values) - 1, 1)) * (plot_w - 1))
                lbl = str(x_values[i])[:6]
                ticks += " " * max(0, pos - len(ticks) + 9) + lbl
            lines.append(ticks[:width])

        lines.append(f"  {y_label} vs {x_label}")
        # Legend
        legend_parts = [
            f" {self._palette[i % len(self._palette)]}={n}"
            for i, n in enumerate(series_names)
        ]
        lines.append("  Legend:" + "".join(legend_parts)[:width - 10])

        chart = {
            "id": cid,
            "type": "line",
            "config": {
                "title": title, "series_count": len(y_series),
                "point_count": len(x_values), "height": height,
            },
            "ascii": "\n".join(lines),
        }
        self._charts[cid] = chart
        return chart

    # ------------------------------------------------------------------
    # Pie chart (text-based)
    # ------------------------------------------------------------------

    def create_pie_chart(
        self,
        title: str,
        labels: List[str],
        values: List[float],
        width: int = 40,
    ) -> Dict[str, Any]:
        """Create a text-based pie chart showing percentages and bars."""
        cid = uuid.uuid4().hex[:12]
        arr = np.array(values, dtype=float)
        total = float(np.sum(arr)) if len(arr) else 1.0
        total = max(total, 0.001)
        pcts = arr / total * 100

        bar_area = 20
        label_w = max(len(str(l)) for l in labels) if labels else 5

        lines: List[str] = []
        border = "+" + "-" * (width - 2) + "+"
        lines.append(border)
        lines.append("|" + title.center(width - 2) + "|")
        lines.append(border)

        for i, (label, val, pct) in enumerate(zip(labels, values, pcts)):
            ch = self._palette[i % len(self._palette)]
            bar_len = int((pct / 100) * bar_area)
            bar = ch * bar_len
            row = f"  {ch} {label:<{label_w}} {bar:<{bar_area}} {pct:5.1f}%"
            lines.append(row[:width])

        lines.append(border)
        lines.append(f"  Total: {total:.1f}")

        chart = {
            "id": cid,
            "type": "pie",
            "config": {
                "title": title, "labels": labels,
                "values": values, "total": total,
            },
            "ascii": "\n".join(lines),
        }
        self._charts[cid] = chart
        return chart

    # ------------------------------------------------------------------
    # Scatter plot
    # ------------------------------------------------------------------

    def create_scatter_plot(
        self,
        title: str,
        x: List[float],
        y: List[float],
        width: int = 55,
        height: int = 15,
        x_label: str = "X",
        y_label: str = "Y",
        marker: str = "*",
    ) -> Dict[str, Any]:
        """Create an ASCII scatter plot of (x, y) data points."""
        cid = uuid.uuid4().hex[:12]
        xa, ya = np.array(x, dtype=float), np.array(y, dtype=float)
        x_min, x_max = float(np.min(xa)), float(np.max(xa))
        y_min, y_max = float(np.min(ya)), float(np.max(ya))
        x_range = x_max - x_min if x_max != x_min else 1.0
        y_range = y_max - y_min if y_max != y_min else 1.0

        plot_w = width - 10
        plot_h = height

        canvas: List[List[str]] = [
            [" "] * plot_w for _ in range(plot_h)
        ]

        for xi, yi in zip(x, y):
            px = int(((xi - x_min) / x_range) * (plot_w - 1))
            py = int(((yi - y_min) / y_range) * (plot_h - 1))
            py = plot_h - 1 - py
            if 0 <= py < plot_h and 0 <= px < plot_w:
                canvas[py][px] = marker

        lines: List[str] = []
        border = "+" + "-" * (width - 2) + "+"
        lines.append(border)
        lines.append("|" + title.center(width - 2) + "|")
        lines.append(border)

        for r_idx, row in enumerate(canvas):
            y_tick = y_max - (r_idx / max(plot_h - 1, 1)) * y_range
            lines.append(f"{y_tick:>7.1f} |" + "".join(row))

        lines.append(" " * 8 + "+" + "-" * plot_w)
        lines.append(f"  {y_label} vs {x_label}  ({len(x)} points)")

        chart = {
            "id": cid,
            "type": "scatter",
            "config": {
                "title": title, "point_count": len(x),
                "x_range": [x_min, x_max], "y_range": [y_min, y_max],
            },
            "ascii": "\n".join(lines),
        }
        self._charts[cid] = chart
        return chart

    # ------------------------------------------------------------------
    # Stacked bar chart
    # ------------------------------------------------------------------

    def create_stacked_bar(
        self,
        title: str,
        categories: List[str],
        series: Dict[str, List[float]],
        width: int = 55,
    ) -> Dict[str, Any]:
        """Create a horizontal stacked bar chart with multiple series."""
        cid = uuid.uuid4().hex[:12]
        n = len(categories)
        series_names = list(series.keys())

        # Compute totals per category
        totals: List[float] = []
        for i in range(n):
            t = sum(series[s][i] for s in series_names if i < len(series[s]))
            totals.append(t)
        max_total = max(totals) if totals else 1.0
        max_total = max(max_total, 0.001)

        label_w = max(len(str(c)) for c in categories) if categories else 5
        bar_area = width - label_w - 14

        lines: List[str] = []
        border = "+" + "-" * (width - 2) + "+"
        lines.append(border)
        lines.append("|" + title.center(width - 2) + "|")
        lines.append(border)

        for i, cat in enumerate(categories):
            bar_str = ""
            total = totals[i]
            for s_idx, sname in enumerate(series_names):
                val = series[sname][i] if i < len(series[sname]) else 0
                seg_len = int((val / max_total) * bar_area)
                ch = self._palette[s_idx % len(self._palette)]
                bar_str += ch * seg_len

            lbl = str(cat).rjust(label_w)
            row = f"| {lbl} |{bar_str.ljust(bar_area)}| {total:>7.1f} |"
            lines.append(row[:width - 1] + "|")

        lines.append(border)

        # Legend
        legend_parts = [
            f" {self._palette[i % len(self._palette)]}={s}"
            for i, s in enumerate(series_names)
        ]
        lines.append("  Legend:" + "".join(legend_parts)[:width - 10])

        chart = {
            "id": cid,
            "type": "stacked_bar",
            "config": {
                "title": title, "categories": categories,
                "series_count": len(series),
            },
            "ascii": "\n".join(lines),
        }
        self._charts[cid] = chart
        return chart

    # ------------------------------------------------------------------
    # Heatmap
    # ------------------------------------------------------------------

    def create_heatmap(
        self,
        title: str,
        row_labels: List[str],
        col_labels: List[str],
        data: List[List[float]],
        width: int = 60,
    ) -> Dict[str, Any]:
        """Create a character-based intensity heatmap.

        Uses a 5-level intensity palette: ``' ', '.', 'o', 'O', '#'``.
        """
        cid = uuid.uuid4().hex[:12]
        arr = np.array(data, dtype=float)
        d_min, d_max = float(np.min(arr)), float(np.max(arr))
        d_range = d_max - d_min if d_max != d_min else 1.0

        intensity = " .oO#"
        label_w = max(len(str(r)) for r in row_labels) if row_labels else 4
        cell_w = max(3, min(6, (width - label_w - 4) // max(len(col_labels), 1)))

        lines: List[str] = []
        border = "+" + "-" * (width - 2) + "+"
        lines.append(border)
        lines.append("|" + title.center(width - 2) + "|")
        lines.append(border)

        # Column headers
        header = " " * (label_w + 2) + "".join(
            str(c)[:cell_w].center(cell_w) for c in col_labels
        )
        lines.append(header[:width])
        lines.append(" " * (label_w + 1) + "+" + "-" * (len(col_labels) * cell_w))

        for r_idx, rlabel in enumerate(row_labels):
            row_str = str(rlabel).rjust(label_w) + " |"
            for c_idx in range(len(col_labels)):
                val = data[r_idx][c_idx] if r_idx < len(data) and c_idx < len(data[r_idx]) else 0
                norm = (val - d_min) / d_range
                level = int(norm * (len(intensity) - 1))
                level = max(0, min(level, len(intensity) - 1))
                ch = intensity[level]
                cell = (ch * cell_w)
                row_str += cell
            lines.append(row_str[:width])

        lines.append(border)
        lines.append(f"  Intensity: '{intensity}' (low to high)")
        lines.append(f"  Range: {d_min:.1f} - {d_max:.1f}")

        chart = {
            "id": cid,
            "type": "heatmap",
            "config": {
                "title": title,
                "rows": len(row_labels),
                "cols": len(col_labels),
                "range": [d_min, d_max],
            },
            "ascii": "\n".join(lines),
        }
        self._charts[cid] = chart
        return chart

    # ------------------------------------------------------------------
    # Area chart
    # ------------------------------------------------------------------

    def create_area_chart(
        self,
        title: str,
        x_values: List[Any],
        y_values: List[float],
        width: int = 55,
        height: int = 12,
        fill_char: str = ":",
        line_char: str = "#",
        x_label: str = "X",
        y_label: str = "Y",
    ) -> Dict[str, Any]:
        """Create an area chart (filled line chart)."""
        cid = uuid.uuid4().hex[:12]
        arr = np.array(y_values, dtype=float)
        y_min = 0.0
        y_max = float(np.max(arr)) if len(arr) else 1.0
        y_max = max(y_max, 0.001)
        y_range = y_max - y_min

        plot_w = width - 10
        plot_h = height

        canvas: List[List[str]] = [
            [" "] * plot_w for _ in range(plot_h)
        ]

        n = len(y_values)
        for i in range(n):
            x_pos = int((i / max(n - 1, 1)) * (plot_w - 1))
            y_pos_raw = int((y_values[i] / y_max) * (plot_h - 1))
            line_row = plot_h - 1 - y_pos_raw
            # Fill from line_row down to bottom
            for r in range(plot_h):
                if 0 <= x_pos < plot_w:
                    if r == line_row:
                        canvas[r][x_pos] = line_char
                    elif r > line_row:
                        canvas[r][x_pos] = fill_char

        lines: List[str] = []
        border = "+" + "-" * (width - 2) + "+"
        lines.append(border)
        lines.append("|" + title.center(width - 2) + "|")
        lines.append(border)

        for r_idx, row in enumerate(canvas):
            y_tick = y_max - (r_idx / max(plot_h - 1, 1)) * y_range
            lines.append(f"{y_tick:>7.1f} |" + "".join(row))

        lines.append(" " * 8 + "+" + "-" * plot_w)
        lines.append(f"  {y_label} vs {x_label}")

        chart = {
            "id": cid,
            "type": "area",
            "config": {
                "title": title, "point_count": n,
                "y_range": [y_min, y_max],
            },
            "ascii": "\n".join(lines),
        }
        self._charts[cid] = chart
        return chart

    # ------------------------------------------------------------------
    # Histogram
    # ------------------------------------------------------------------

    def create_histogram(
        self,
        title: str,
        values: List[float],
        bins: int = 10,
        width: int = 50,
        height: int = 10,
        x_label: str = "Value",
        y_label: str = "Frequency",
    ) -> Dict[str, Any]:
        """Create a histogram (vertical bar distribution)."""
        cid = uuid.uuid4().hex[:12]
        arr = np.array(values, dtype=float)
        counts, edges = np.histogram(arr, bins=bins)
        max_count = int(np.max(counts)) if len(counts) else 1
        max_count = max(max_count, 1)

        bar_w = max(1, (width - 10) // bins)

        lines: List[str] = []
        border = "+" + "-" * (width - 2) + "+"
        lines.append(border)
        lines.append("|" + title.center(width - 2) + "|")
        lines.append(border)

        for row_idx in range(height, 0, -1):
            threshold = (row_idx / height) * max_count
            row_chars: List[str] = []
            for c in counts:
                if c >= threshold:
                    row_chars.append(self._fill_char * bar_w)
                else:
                    row_chars.append(" " * bar_w)
            y_tick = f"{threshold:>5.0f}"
            lines.append(f" {y_tick}|" + "".join(row_chars))

        baseline = "      +" + "-" * (bins * bar_w)
        lines.append(baseline[:width])

        # Edge labels
        edge_line = "       "
        step = max(1, bins // 5)
        for i in range(0, bins + 1, step):
            pos = i * bar_w
            lbl = f"{edges[i]:.0f}"
            edge_line += " " * max(0, pos - len(edge_line) + 7) + lbl
        lines.append(edge_line[:width])

        lines.append(f"  {y_label} vs {x_label}  (n={len(values)})")

        chart = {
            "id": cid,
            "type": "histogram",
            "config": {
                "title": title, "bins": bins,
                "count": len(values),
                "range": [float(edges[0]), float(edges[-1])],
            },
            "ascii": "\n".join(lines),
        }
        self._charts[cid] = chart
        return chart

    # ------------------------------------------------------------------
    # Listing / stats
    # ------------------------------------------------------------------

    def list_charts(self) -> List[Dict[str, Any]]:
        """Return summary dicts for all created charts."""
        return [
            {"id": c["id"], "type": c["type"], "config": c["config"]}
            for c in self._charts.values()
        ]

    def get_chart(self, chart_id: str) -> Optional[Dict[str, Any]]:
        """Return a chart by its ID, or None."""
        return self._charts.get(chart_id)

    def get_stats(self) -> Dict[str, Any]:
        """Return summary statistics about the chart engine."""
        type_counts: Dict[str, int] = {}
        for c in self._charts.values():
            t = c["type"]
            type_counts[t] = type_counts.get(t, 0) + 1
        return {
            "id": self.id,
            "total_charts": len(self._charts),
            "by_type": type_counts,
        }
