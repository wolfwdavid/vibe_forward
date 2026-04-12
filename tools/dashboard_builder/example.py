#!/usr/bin/env python3
"""
AI Dashboard Builder - Comprehensive Demo

Demonstrates the full pipeline: dashboard creation, data source binding,
chart rendering (bar, line, pie, heatmap, scatter, area, histogram),
KPI widgets, grid layout, themes, filters, ASCII rendering, data refresh,
HTML export, JSON export, and dashboard statistics.
"""

import sys
import os
import importlib

# ---------------------------------------------------------------------------
# Robust import that works whether run as a script or as a module
# ---------------------------------------------------------------------------
_pkg_dir = os.path.dirname(os.path.abspath(__file__))
_parent_dir = os.path.dirname(_pkg_dir)
if _parent_dir not in sys.path:
    sys.path.insert(0, _parent_dir)

_pkg = importlib.import_module("150_ai_dashboard_builder")
AIDashboardBuilder = _pkg.AIDashboardBuilder
ChartEngine = _pkg.ChartEngine
WidgetLibrary = _pkg.WidgetLibrary
LayoutEngine = _pkg.LayoutEngine
DataSourceManager = _pkg.DataSourceManager
ThemeManager = _pkg.ThemeManager
FilterManager = _pkg.FilterManager
DashboardExporter = _pkg.DashboardExporter


def separator(title: str) -> None:
    """Print a formatted section separator."""
    width = 70
    print(f"\n{'=' * width}")
    print(f"  {title}")
    print(f"{'=' * width}\n")


def main() -> None:
    """Run the full AI Dashboard Builder demonstration."""

    separator("AI Dashboard Builder v" + AIDashboardBuilder.VERSION)
    print("The most advanced AI dashboard builder.")
    print("Combines best of Grafana, Tableau, Metabase, Superset, Looker.")
    print("Standard library + numpy only. No external frameworks.\n")

    # ------------------------------------------------------------------
    # 1. Create a dashboard
    # ------------------------------------------------------------------
    separator("1. Create a New Dashboard")

    builder = AIDashboardBuilder()
    dash = builder.create_dashboard(
        name="Sales Performance Dashboard",
        description="Quarterly sales analytics across all regions and products.",
    )
    print(f"Dashboard ID:   {dash['id']}")
    print(f"Dashboard Name: {dash['name']}")
    print(f"Version:        {dash['version']}")

    # ------------------------------------------------------------------
    # 2. Add data sources
    # ------------------------------------------------------------------
    separator("2. Register Data Sources")

    sales_data = [
        {"month": "Jan", "region": "North", "revenue": 12500, "units": 320, "cost": 8200},
        {"month": "Feb", "region": "North", "revenue": 14200, "units": 380, "cost": 9100},
        {"month": "Mar", "region": "North", "revenue": 16800, "units": 440, "cost": 10500},
        {"month": "Apr", "region": "South", "revenue": 11000, "units": 290, "cost": 7500},
        {"month": "May", "region": "South", "revenue": 13500, "units": 350, "cost": 8800},
        {"month": "Jun", "region": "South", "revenue": 15200, "units": 410, "cost": 9600},
        {"month": "Jul", "region": "East",  "revenue": 18000, "units": 500, "cost": 11200},
        {"month": "Aug", "region": "East",  "revenue": 19500, "units": 530, "cost": 12000},
        {"month": "Sep", "region": "East",  "revenue": 17200, "units": 460, "cost": 10800},
        {"month": "Oct", "region": "West",  "revenue": 9800,  "units": 250, "cost": 6500},
        {"month": "Nov", "region": "West",  "revenue": 11200, "units": 300, "cost": 7200},
        {"month": "Dec", "region": "West",  "revenue": 13800, "units": 370, "cost": 8900},
    ]

    ds1 = builder.add_data_source("sales", sales_data, "Monthly sales by region")
    print(f"Source '{ds1['source']}': {ds1['row_count']} rows, fields={ds1['fields']}")

    # Add a computed field: profit
    builder.data_sources.add_computed_field(
        "sales", "profit", lambda r: r["revenue"] - r["cost"]
    )
    print("Added computed field: profit = revenue - cost")

    kpi_data = [
        {"metric": "Active Users",   "value": 14523, "target": 15000},
        {"metric": "Conversion Rate", "value": 3.8,   "target": 4.0},
        {"metric": "Avg Order Value", "value": 87.50, "target": 95.0},
        {"metric": "NPS Score",       "value": 72,    "target": 80},
    ]

    ds2 = builder.add_data_source("kpis", kpi_data, "Key performance indicators")
    print(f"Source '{ds2['source']}': {ds2['row_count']} rows, fields={ds2['fields']}")

    # Query example
    profit_data = builder.data_sources.query("sales", fields=["month", "region", "profit"])
    print(f"\nSample query (profit): {profit_data[:3]} ...")

    # Aggregation example
    total_revenue = builder.data_sources.aggregate("sales", "revenue", "sum")
    avg_revenue = builder.data_sources.aggregate("sales", "revenue", "mean")
    print(f"Total revenue: ${total_revenue:,.0f}")
    print(f"Average revenue: ${avg_revenue:,.0f}")

    revenue_by_region = builder.data_sources.aggregate(
        "sales", "revenue", "sum", group_by="region"
    )
    print(f"Revenue by region: {revenue_by_region}")

    # ------------------------------------------------------------------
    # 3. Create bar chart
    # ------------------------------------------------------------------
    separator("3. Bar Chart - Revenue by Region")

    regions = list(revenue_by_region.keys())
    region_values = list(revenue_by_region.values())

    bar_chart = builder.add_chart(
        "bar",
        title="Revenue by Region",
        categories=regions,
        values=region_values,
        width=55,
    )
    print(bar_chart["ascii"])

    # ------------------------------------------------------------------
    # 4. Create line chart
    # ------------------------------------------------------------------
    separator("4. Line Chart - Monthly Trends")

    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    revenue_trend = [r["revenue"] for r in sales_data]
    cost_trend = [r["cost"] for r in sales_data]
    profit_trend = [r["revenue"] - r["cost"] for r in sales_data]

    line_chart = builder.add_chart(
        "line",
        title="Monthly Revenue vs Cost vs Profit",
        x_values=months,
        y_series={
            "Revenue": revenue_trend,
            "Cost": cost_trend,
            "Profit": profit_trend,
        },
        width=65,
        height=14,
        x_label="Month",
        y_label="Amount ($)",
    )
    print(line_chart["ascii"])

    # ------------------------------------------------------------------
    # 5. Create pie chart
    # ------------------------------------------------------------------
    separator("5. Pie Chart - Revenue Distribution")

    pie_chart = builder.add_chart(
        "pie",
        title="Revenue Share by Region",
        labels=regions,
        values=region_values,
        width=50,
    )
    print(pie_chart["ascii"])

    # ------------------------------------------------------------------
    # 6. Create heatmap
    # ------------------------------------------------------------------
    separator("6. Heatmap - Monthly Performance by Region")

    # Build a matrix: rows=regions, cols=quarters
    heatmap_data = []
    region_list = ["North", "South", "East", "West"]
    quarter_labels = ["Q1", "Q2", "Q3", "Q4"]

    for region in region_list:
        region_rows = [r for r in sales_data if r["region"] == region]
        q_vals = []
        for q_start in range(0, len(region_rows), 3):
            q_slice = region_rows[q_start:q_start + 3]
            q_vals.append(sum(r["revenue"] for r in q_slice) if q_slice else 0)
        # Pad if fewer than 4 quarters
        while len(q_vals) < 4:
            q_vals.append(0)
        heatmap_data.append(q_vals)

    heatmap = builder.add_chart(
        "heatmap",
        title="Quarterly Revenue Heatmap",
        row_labels=region_list,
        col_labels=quarter_labels,
        data=heatmap_data,
        width=50,
    )
    print(heatmap["ascii"])

    # ------------------------------------------------------------------
    # 7. Create scatter plot
    # ------------------------------------------------------------------
    separator("7. Scatter Plot - Revenue vs Units Sold")

    scatter_x = [r["units"] for r in sales_data]
    scatter_y = [r["revenue"] for r in sales_data]

    scatter = builder.add_chart(
        "scatter",
        title="Revenue vs Units Sold",
        x=scatter_x,
        y=scatter_y,
        width=55,
        height=12,
        x_label="Units",
        y_label="Revenue ($)",
    )
    print(scatter["ascii"])

    # ------------------------------------------------------------------
    # 8. KPI widgets
    # ------------------------------------------------------------------
    separator("8. KPI Widgets")

    kpi1 = builder.add_widget(
        "kpi_card",
        label="Total Revenue",
        value=total_revenue,
        delta=12.5,
        prefix="$",
        width=32,
    )
    print(kpi1["ascii"])

    kpi2 = builder.add_widget(
        "kpi_card",
        label="Active Users",
        value=14523,
        delta=5.2,
        width=32,
    )
    print(kpi2["ascii"])

    kpi3 = builder.add_widget(
        "kpi_card",
        label="Conversion Rate",
        value=3.8,
        delta=-0.3,
        suffix="%",
        width=32,
    )
    print(kpi3["ascii"])

    # ------------------------------------------------------------------
    # 9. Gauge and sparkline widgets
    # ------------------------------------------------------------------
    separator("9. Gauge and Sparkline Widgets")

    gauge = builder.add_widget(
        "gauge",
        label="Server CPU",
        value=73.5,
        min_val=0,
        max_val=100,
        thresholds={"warning": 60, "danger": 85},
        width=45,
    )
    print(gauge["ascii"])

    spark = builder.add_widget(
        "sparkline",
        label="Traffic (7d)",
        values=[120, 145, 132, 168, 155, 190, 178],
        width=45,
    )
    print(spark["ascii"])

    counter = builder.add_widget(
        "counter",
        label="Orders Today",
        value=347,
        target=500,
        width=30,
    )
    print(counter["ascii"])

    # ------------------------------------------------------------------
    # 10. Data table widget
    # ------------------------------------------------------------------
    separator("10. Data Table Widget")

    table = builder.add_widget(
        "data_table",
        title="Top Regions by Revenue",
        columns=["Region", "Revenue", "Units", "Profit"],
        rows=[
            ["East",  "$54,700", "1,490", "$20,700"],
            ["North", "$43,500", "1,140", "$15,700"],
            ["South", "$39,700", "1,050", "$13,800"],
            ["West",  "$34,800", "920",   "$12,200"],
        ],
    )
    print(table["ascii"])

    # ------------------------------------------------------------------
    # 11. Set grid layout
    # ------------------------------------------------------------------
    separator("11. Grid Layout")

    # Place KPI widgets across the top row
    builder.set_layout(kpi1["id"], row=0, col=0, width=4, height=2)
    builder.set_layout(kpi2["id"], row=0, col=4, width=4, height=2)
    builder.set_layout(kpi3["id"], row=0, col=8, width=4, height=2)

    # Charts in the middle
    builder.set_layout(bar_chart["id"], row=2, col=0, width=6, height=4)
    builder.set_layout(pie_chart["id"], row=2, col=6, width=6, height=4)
    builder.set_layout(line_chart["id"], row=6, col=0, width=12, height=5)

    # Bottom row
    builder.set_layout(gauge["id"], row=11, col=0, width=4, height=2)
    builder.set_layout(spark["id"], row=11, col=4, width=4, height=2)
    builder.set_layout(counter["id"], row=11, col=8, width=4, height=2)

    print("Grid layout configured!")
    print(builder.layout.render_grid())

    layout_stats = builder.layout.get_stats()
    print(f"\nLayout stats: {layout_stats['placement_count']} items placed, "
          f"{layout_stats['used_cells']} cells used, "
          f"{layout_stats['utilisation']:.0%} utilisation")

    # ------------------------------------------------------------------
    # 12. Apply theme
    # ------------------------------------------------------------------
    separator("12. Apply Dashboard Theme")

    print("Available themes:")
    for t in builder.themes.list_themes():
        marker = " <-- active" if t["name"] == builder.themes.get_active_theme() else ""
        print(f"  - {t['name']}: {t['display_name']}{marker}")

    theme_result = builder.set_theme("dark")
    print(f"\nApplied theme: {theme_result['display_name']}")
    print(f"Background:    {theme_result['background']}")
    print(f"Accent:        {theme_result['accent']}")

    # ------------------------------------------------------------------
    # 13. Add filters
    # ------------------------------------------------------------------
    separator("13. Dashboard Filters")

    f1 = builder.add_filter(
        "dropdown",
        name="region",
        field="region",
        options=["North", "South", "East", "West"],
        label="Region",
    )
    print(f"Filter: {f1['label']} (type={f1['type']})")

    f2 = builder.add_filter(
        "numeric_range",
        name="revenue_range",
        field="revenue",
        low=0,
        high=20000,
        label="Revenue Range",
    )
    print(f"Filter: {f2['label']} (type={f2['type']})")

    f3 = builder.add_filter(
        "text_search",
        name="search",
        field="month",
        placeholder="Search month...",
        label="Search",
    )
    print(f"Filter: {f3['label']} (type={f3['type']})")

    f4 = builder.add_filter(
        "toggle",
        name="show_profit",
        field="show_profit",
        on_value=True,
        off_value=False,
        default_on=True,
        label="Show Profit",
    )
    print(f"Filter: {f4['label']} (type={f4['type']})")

    # Set a filter value
    builder.filters.set_value("region", "East")
    print(f"\nSet region filter to: East")
    print(f"Active filters: {builder.filters.get_active_filter_values()}")
    print(f"\nFilter bar (ASCII):")
    print(builder.filters.render_ascii(60))

    # Reset for full render
    builder.filters.reset_all()
    print("\nFilters reset for full dashboard render.")

    # ------------------------------------------------------------------
    # 14. Render full dashboard (ASCII)
    # ------------------------------------------------------------------
    separator("14. Render Full Dashboard")

    rendered = builder.render()
    print(rendered["ascii"])

    # ------------------------------------------------------------------
    # 15. Refresh data
    # ------------------------------------------------------------------
    separator("15. Refresh Dashboard Data")

    # Simulate updated data
    updated_sales = [dict(r) for r in sales_data]
    for row in updated_sales:
        row["revenue"] = int(row["revenue"] * 1.08)  # 8% growth
    builder.data_sources.update_rows("sales", updated_sales)

    refresh_result = builder.refresh()
    print(f"Dashboard refreshed!")
    print(f"  Charts:  {refresh_result['charts']}")
    print(f"  Widgets: {refresh_result['widgets']}")

    new_total = builder.data_sources.aggregate("sales", "revenue", "sum")
    print(f"  Updated total revenue: ${new_total:,.0f}")

    # ------------------------------------------------------------------
    # 16. Export to HTML
    # ------------------------------------------------------------------
    separator("16. Export to HTML")

    html_output = builder.export("html")
    print(f"HTML export generated: {len(html_output)} characters")
    print(f"First 200 chars:\n{html_output[:200]}...")

    # ------------------------------------------------------------------
    # 17. Export to JSON
    # ------------------------------------------------------------------
    separator("17. Export to JSON (Dashboard-as-Code)")

    json_output = builder.export("json")
    print(f"JSON export generated: {len(json_output)} characters")
    print(f"First 300 chars:\n{json_output[:300]}...")

    # ------------------------------------------------------------------
    # 18. Export summary report
    # ------------------------------------------------------------------
    separator("18. Export Summary Report")

    report = builder.export("report")
    print(report)

    # ------------------------------------------------------------------
    # 19. Dashboard statistics
    # ------------------------------------------------------------------
    separator("19. Dashboard Statistics")

    stats = builder.get_stats()
    print(f"Dashboard: {stats['name']} (v{stats['version']})")
    print(f"  ID:         {stats['id']}")
    print(f"  Theme:      {stats['theme']}")
    print(f"  Charts:     {stats['charts']}")
    print(f"  Widgets:    {stats['widgets']}")
    print(f"  Rendered:   {stats['rendered']}")
    print(f"\nData Sources:")
    ds_stats = stats['data_sources']
    print(f"  Sources:    {ds_stats['source_count']}")
    print(f"  Total rows: {ds_stats['total_rows']}")
    print(f"  Refreshes:  {ds_stats['refresh_count']}")
    print(f"\nLayout:")
    ly_stats = stats['layout']
    print(f"  Placements: {ly_stats['placement_count']}")
    print(f"  Used cells: {ly_stats['used_cells']}")
    print(f"  Utilisation:{ly_stats['utilisation']:.0%}")
    print(f"\nFilters:")
    fl_stats = stats['filters']
    print(f"  Total:      {fl_stats['total_filters']}")
    print(f"  Active:     {fl_stats['active_filters']}")
    print(f"\nChart Engine:")
    ce_stats = stats['chart_engine']
    print(f"  Total:      {ce_stats['total_charts']}")
    print(f"  By type:    {ce_stats['by_type']}")
    print(f"\nWidget Library:")
    wl_stats = stats['widget_library']
    print(f"  Total:      {wl_stats['total_widgets']}")
    print(f"  By type:    {wl_stats['by_type']}")
    print(f"\nExporter:")
    ex_stats = stats['exporter']
    print(f"  Total exports: {ex_stats['total_exports']}")
    print(f"  By format:     {ex_stats['by_format']}")

    # ------------------------------------------------------------------
    # 20. Additional chart types
    # ------------------------------------------------------------------
    separator("20. Additional Chart Types")

    # Area chart
    area = builder.add_chart(
        "area",
        title="Website Traffic (Area)",
        x_values=months,
        y_values=[1200, 1500, 1350, 1680, 1550, 1900, 2100, 1950, 2200, 2050, 2400, 2800],
        width=55,
        height=10,
        x_label="Month",
        y_label="Visitors",
    )
    print(area["ascii"])
    print()

    # Histogram
    import numpy as np
    np.random.seed(42)
    sample_data = list(np.random.normal(50, 15, 200))
    hist = builder.add_chart(
        "histogram",
        title="Response Time Distribution",
        values=sample_data,
        bins=12,
        width=55,
        height=10,
        x_label="Response Time (ms)",
        y_label="Frequency",
    )
    print(hist["ascii"])
    print()

    # Stacked bar
    stacked = builder.add_chart(
        "stacked_bar",
        title="Revenue Breakdown by Category",
        categories=["North", "South", "East", "West"],
        series={
            "Products": [25000, 20000, 30000, 18000],
            "Services": [12000, 14000, 18000, 10000],
            "Support":  [6500,  5700,  6700,  6800],
        },
        width=60,
    )
    print(stacked["ascii"])
    print()

    # Vertical bar
    vert_bar = builder.add_chart(
        "bar_vertical",
        title="Quarterly Targets",
        categories=["Q1", "Q2", "Q3", "Q4"],
        values=[85, 92, 78, 95],
        width=45,
        height=10,
    )
    print(vert_bar["ascii"])

    # ------------------------------------------------------------------
    # 21. Additional widget types
    # ------------------------------------------------------------------
    separator("21. Additional Widget Types")

    alert_ok = builder.add_widget(
        "alert",
        label="Database",
        status="ok",
        message="All systems operational",
        width=45,
    )
    print(alert_ok["ascii"])
    print()

    alert_warn = builder.add_widget(
        "alert",
        label="API Latency",
        status="warning",
        message="P99 latency above 200ms threshold",
        width=45,
    )
    print(alert_warn["ascii"])
    print()

    text_w = builder.add_widget(
        "text",
        title="Dashboard Notes",
        content="This dashboard tracks quarterly sales performance across all four regions. "
                "Revenue targets are based on 2025 annual planning. Data refreshes every 15 minutes "
                "from the central data warehouse. Contact analytics@company.com for questions.",
        width=55,
    )
    print(text_w["ascii"])
    print()

    stat = builder.add_widget(
        "stat_card",
        label="Uptime",
        value="99.97%",
        subtitle="Last 30 days",
        width=26,
    )
    print(stat["ascii"])

    # ------------------------------------------------------------------
    # Final summary
    # ------------------------------------------------------------------
    separator("Demo Complete")

    final_stats = builder.get_stats()
    print(f"Dashboard: {final_stats['name']}")
    print(f"  Total charts:  {final_stats['charts']}")
    print(f"  Total widgets: {final_stats['widgets']}")
    print(f"  Theme:         {final_stats['theme']}")
    print(f"  Exports:       {final_stats['exporter']['total_exports']}")
    print(f"\nAll {len(ChartEngine.CHART_TYPES)} chart types demonstrated.")
    print(f"All {len(WidgetLibrary.WIDGET_TYPES)} widget types demonstrated.")
    print(f"All {len(DashboardExporter.FORMATS)} export formats demonstrated.")
    print("\nAI Dashboard Builder - Production-quality ASCII dashboards.")


if __name__ == "__main__":
    main()
