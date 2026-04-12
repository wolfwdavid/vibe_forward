"""
Main orchestrator for AI Dashboard Builder.

The :class:`AIDashboardBuilder` class composes all sub-modules into a
single high-level API for creating, populating, theming, filtering,
rendering, and exporting interactive ASCII dashboards.
"""

import uuid
import time
from typing import Optional, List, Dict, Any

from .charts import ChartEngine
from .widgets import WidgetLibrary
from .layout import LayoutEngine
from .data_source import DataSourceManager
from .themes import ThemeManager
from .filters import FilterManager
from .exporter import DashboardExporter


class AIDashboardBuilder:
    """High-level orchestrator that wires together all sub-modules.

    Typical workflow::

        builder = AIDashboardBuilder()
        builder.create_dashboard("Sales Overview")
        builder.add_data_source("sales", rows=[...])
        chart = builder.add_chart("bar", title="Revenue", ...)
        widget = builder.add_widget("kpi_card", label="Total", value=1000)
        builder.set_layout(chart["id"], row=0, col=0, width=6, height=4)
        builder.set_theme("dark")
        builder.add_filter("dropdown", name="region", ...)
        rendered = builder.render()
        html = builder.export("html")

    Attributes:
        VERSION: Library version string.
    """

    VERSION: str = "1.0.0"

    # Supported chart / widget types (delegated to sub-modules)
    CHART_TYPES: List[str] = ChartEngine.CHART_TYPES
    WIDGET_TYPES: List[str] = WidgetLibrary.WIDGET_TYPES
    THEMES: List[str] = ThemeManager.AVAILABLE_THEMES

    def __init__(self) -> None:
        self.id: str = uuid.uuid4().hex[:12]
        self.created_at: float = time.time()

        # Sub-modules
        self.charts: ChartEngine = ChartEngine()
        self.widgets: WidgetLibrary = WidgetLibrary()
        self.layout: LayoutEngine = LayoutEngine()
        self.data_sources: DataSourceManager = DataSourceManager()
        self.themes: ThemeManager = ThemeManager()
        self.filters: FilterManager = FilterManager()
        self.exporter: DashboardExporter = DashboardExporter()

        # Dashboard state
        self._name: str = ""
        self._description: str = ""
        self._chart_ids: List[str] = []
        self._widget_ids: List[str] = []
        self._rendered: bool = False
        self._last_render: Optional[Dict[str, Any]] = None

    # ------------------------------------------------------------------
    # Dashboard creation
    # ------------------------------------------------------------------

    def create_dashboard(
        self,
        name: str,
        description: str = "",
    ) -> Dict[str, Any]:
        """Initialise a new dashboard.

        Args:
            name: Dashboard display name.
            description: Optional description.

        Returns:
            Summary dict with *id*, *name*, and *created_at*.
        """
        self._name = name
        self._description = description
        self._chart_ids = []
        self._widget_ids = []
        self._rendered = False
        self._last_render = None
        return {
            "id": self.id,
            "name": name,
            "description": description,
            "created_at": self.created_at,
            "version": self.VERSION,
        }

    # ------------------------------------------------------------------
    # Data sources
    # ------------------------------------------------------------------

    def add_data_source(
        self,
        name: str,
        rows: List[Dict[str, Any]],
        description: str = "",
    ) -> Dict[str, Any]:
        """Register a data source for charts and widgets to consume."""
        return self.data_sources.register(name, rows, description)

    # ------------------------------------------------------------------
    # Charts
    # ------------------------------------------------------------------

    def add_chart(
        self,
        chart_type: str,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Add a chart to the dashboard.

        Args:
            chart_type: One of :attr:`CHART_TYPES`.
            **kwargs: Passed to the corresponding ``create_*`` method
                on :class:`ChartEngine`.

        Returns:
            Chart dict with ``id``, ``type``, ``config``, and ``ascii``.
        """
        creators = {
            "bar_horizontal": self.charts.create_bar_chart,
            "bar": self.charts.create_bar_chart,
            "bar_vertical": self.charts.create_vertical_bar_chart,
            "line": self.charts.create_line_chart,
            "pie": self.charts.create_pie_chart,
            "scatter": self.charts.create_scatter_plot,
            "stacked_bar": self.charts.create_stacked_bar,
            "heatmap": self.charts.create_heatmap,
            "area": self.charts.create_area_chart,
            "histogram": self.charts.create_histogram,
        }
        fn = creators.get(chart_type)
        if fn is None:
            available = ", ".join(sorted(creators.keys()))
            raise ValueError(
                f"Unknown chart type '{chart_type}'. Available: {available}"
            )
        result = fn(**kwargs)
        self._chart_ids.append(result["id"])
        self._rendered = False
        return result

    # ------------------------------------------------------------------
    # Widgets
    # ------------------------------------------------------------------

    def add_widget(
        self,
        widget_type: str,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Add a widget to the dashboard.

        Args:
            widget_type: One of :attr:`WIDGET_TYPES`.
            **kwargs: Passed to the corresponding method on
                :class:`WidgetLibrary`.

        Returns:
            Widget dict with ``id``, ``type``, ``config``, and ``ascii``.
        """
        creators = {
            "kpi_card": self.widgets.kpi_card,
            "gauge": self.widgets.gauge,
            "data_table": self.widgets.data_table,
            "sparkline": self.widgets.sparkline,
            "stat_card": self.widgets.stat_card,
            "alert": self.widgets.alert,
            "text": self.widgets.text_widget,
            "counter": self.widgets.counter,
        }
        fn = creators.get(widget_type)
        if fn is None:
            available = ", ".join(sorted(creators.keys()))
            raise ValueError(
                f"Unknown widget type '{widget_type}'. Available: {available}"
            )
        result = fn(**kwargs)
        self._widget_ids.append(result["id"])
        self._rendered = False
        return result

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def set_layout(
        self,
        item_id: str,
        row: int = 0,
        col: int = 0,
        width: int = 6,
        height: int = 2,
        item_type: str = "auto",
    ) -> Dict[str, Any]:
        """Place a chart or widget on the grid.

        If *item_type* is ``"auto"``, it is inferred from registered IDs.
        """
        if item_type == "auto":
            if item_id in self._chart_ids:
                item_type = "chart"
            elif item_id in self._widget_ids:
                item_type = "widget"
            else:
                item_type = "unknown"
        return self.layout.place(item_id, item_type, row, col, width, height)

    def auto_layout(self) -> List[Dict[str, Any]]:
        """Auto-place all charts and widgets that lack explicit placement.

        Widgets are placed first (3-wide), then charts (6-wide or 12-wide).
        Returns the list of generated placements.
        """
        placed_ids = {p["item_id"] for p in self.layout.list_placements()}
        results: List[Dict[str, Any]] = []

        for wid in self._widget_ids:
            if wid not in placed_ids:
                results.append(
                    self.layout.auto_place(wid, "widget", width=4, height=2)
                )

        for cid in self._chart_ids:
            if cid not in placed_ids:
                results.append(
                    self.layout.auto_place(cid, "chart", width=6, height=4)
                )

        return results

    # ------------------------------------------------------------------
    # Themes
    # ------------------------------------------------------------------

    def set_theme(self, name: str) -> Dict[str, Any]:
        """Apply a theme to the entire dashboard.

        Propagates palette / character settings to sub-modules.
        """
        result = self.themes.set_theme(name)

        # Propagate to chart engine
        palette = self.themes.get_chart_palette()
        # Convert colour hex codes to single characters for ASCII
        ascii_chars = ["#", "*", "+", "o", "~", "@", "=", "%"]
        self.charts.set_palette(ascii_chars)
        bar_filled, bar_empty = self.themes.get_bar_chars()
        self.charts.set_fill_char(bar_filled)

        # Propagate to widget library
        self.widgets.set_bar_chars(bar_filled, bar_empty)
        self.widgets.set_sparkline_chars(self.themes.get_sparkline_chars())

        self._rendered = False
        return result

    # ------------------------------------------------------------------
    # Filters
    # ------------------------------------------------------------------

    def add_filter(
        self,
        filter_type: str,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Add a dashboard-level filter.

        Args:
            filter_type: ``"dropdown"``, ``"date_range"``, ``"numeric_range"``,
                ``"text_search"``, or ``"toggle"``.
            **kwargs: Passed to the corresponding method on
                :class:`FilterManager`.

        Returns:
            Filter summary dict.
        """
        creators = {
            "dropdown": self.filters.add_dropdown,
            "date_range": self.filters.add_date_range,
            "numeric_range": self.filters.add_numeric_range,
            "text_search": self.filters.add_text_search,
            "toggle": self.filters.add_toggle,
        }
        fn = creators.get(filter_type)
        if fn is None:
            available = ", ".join(sorted(creators.keys()))
            raise ValueError(
                f"Unknown filter type '{filter_type}'. Available: {available}"
            )
        return fn(**kwargs)

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def render(self) -> Dict[str, Any]:
        """Render the full dashboard, collecting all components.

        Returns a comprehensive state dict used for display and export.
        The ``ascii`` key contains the full ASCII rendering.
        """
        # Apply active filters to data sources
        active_filters = self.filters.get_active_filter_values()
        self.data_sources.set_active_filters(active_filters)

        # Auto-layout anything not yet placed
        self.auto_layout()

        # Collect charts
        charts: List[Dict[str, Any]] = []
        for cid in self._chart_ids:
            chart = self.charts.get_chart(cid)
            if chart:
                charts.append(chart)

        # Collect widgets
        widgets: List[Dict[str, Any]] = []
        for wid in self._widget_ids:
            widget = self.widgets.get_widget(wid)
            if widget:
                widgets.append(widget)

        # Build full ASCII render
        width = 70
        sep = "=" * width
        parts: List[str] = [
            sep,
            self._name.center(width),
            f"AI Dashboard Builder v{self.VERSION}".center(width),
            sep,
        ]

        # Filters bar
        filter_list = self.filters.list_filters()
        if filter_list:
            parts.append(self.filters.render_ascii(width))
            parts.append("")

        # Widgets
        for w in widgets:
            parts.append(w.get("ascii", ""))
            parts.append("")

        # Charts
        for c in charts:
            parts.append(c.get("ascii", ""))
            parts.append("")

        # Grid layout
        layout_ascii = self.layout.render_grid()
        parts.append("GRID LAYOUT:")
        parts.append(layout_ascii)
        parts.append(sep)

        state: Dict[str, Any] = {
            "id": self.id,
            "name": self._name,
            "description": self._description,
            "version": self.VERSION,
            "created_at": self.created_at,
            "theme": self.themes.get_full_theme(),
            "data_sources": self.data_sources.list_sources(),
            "charts": charts,
            "widgets": widgets,
            "filters": filter_list,
            "layout": self.layout.export_layout(),
            "layout_ascii": layout_ascii,
            "ascii": "\n".join(parts),
        }

        self._rendered = True
        self._last_render = state
        return state

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def export(
        self,
        fmt: str = "html",
        **kwargs: Any,
    ) -> str:
        """Export the dashboard in the given format.

        Renders first if needed.  Supported formats: ``html``, ``text``,
        ``json``, ``report``.
        """
        if not self._rendered or self._last_render is None:
            self.render()
        state = self._last_render

        exporters = {
            "html": self.exporter.to_html,
            "text": self.exporter.to_text,
            "json": self.exporter.to_json,
            "report": self.exporter.to_report,
        }
        fn = exporters.get(fmt)
        if fn is None:
            available = ", ".join(sorted(exporters.keys()))
            raise ValueError(
                f"Unknown export format '{fmt}'. Available: {available}"
            )
        return fn(state, **kwargs)

    # ------------------------------------------------------------------
    # Refresh
    # ------------------------------------------------------------------

    def refresh(self) -> Dict[str, Any]:
        """Re-render the dashboard (simulates data refresh).

        Increments a refresh counter and returns updated state.
        """
        self._rendered = False
        state = self.render()
        return {
            "refreshed": True,
            "name": self._name,
            "charts": len(self._chart_ids),
            "widgets": len(self._widget_ids),
        }

    # ------------------------------------------------------------------
    # Stats / inspection
    # ------------------------------------------------------------------

    def get_stats(self) -> Dict[str, Any]:
        """Return comprehensive dashboard statistics."""
        return {
            "id": self.id,
            "name": self._name,
            "version": self.VERSION,
            "charts": len(self._chart_ids),
            "widgets": len(self._widget_ids),
            "rendered": self._rendered,
            "theme": self.themes.get_active_theme(),
            "data_sources": self.data_sources.get_stats(),
            "layout": self.layout.get_stats(),
            "filters": self.filters.get_stats(),
            "chart_engine": self.charts.get_stats(),
            "widget_library": self.widgets.get_stats(),
            "exporter": self.exporter.get_stats(),
        }
