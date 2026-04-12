"""
AI Dashboard Builder - The most advanced AI dashboard builder.

Combines the best ideas from Grafana, Tableau, Metabase, Superset, Looker,
and other leading BI tools into a single, dependency-light Python package.
Build interactive ASCII dashboards with rich chart types, KPI widgets, grid
layouts, theme support, cross-filtering, and multi-format export.

Uses only Python standard library + numpy.
"""

from .dashboard import AIDashboardBuilder
from .charts import ChartEngine
from .widgets import WidgetLibrary
from .layout import LayoutEngine
from .data_source import DataSourceManager
from .themes import ThemeManager
from .filters import FilterManager
from .exporter import DashboardExporter

__version__ = "1.0.0"
__all__ = [
    "AIDashboardBuilder",
    "ChartEngine",
    "WidgetLibrary",
    "LayoutEngine",
    "DataSourceManager",
    "ThemeManager",
    "FilterManager",
    "DashboardExporter",
]
