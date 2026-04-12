"""
AI Trust Dashboard — vibeFORWARD Hackathon (Track 1: Trust & Transparency)

Paste any AI-generated text and instantly see a multi-dimensional trust analysis.
WCAG 2.2 Level AAA compliant.
"""

import streamlit as st
import time

from trust_engine import TrustEngine, TrustReport
from trust_engine.tool_registry import TOOL_REGISTRY, CATEGORIES
from ui.components import create_gauge_chart, create_radar_chart, create_score_bars, create_category_gauge
from ui.styles import CUSTOM_CSS

# ── Page Config ──

st.set_page_config(
    page_title="AI Trust Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject lang attribute, skip nav, and AAA styles
st.markdown(
    '<a class="skip-nav" href="#main-content">Skip to main content</a>',
    unsafe_allow_html=True,
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ── Example Texts ──

EXAMPLES = {
    "Select an example...": "",
    "Well-sourced technical claim": (
        "According to Smith et al. (2024), the GPT-4 model achieved 86.4% accuracy on the MMLU benchmark, "
        "representing a 15.2% improvement over GPT-3.5. The evaluation was conducted on 14,042 multiple-choice "
        "questions across 57 subjects. However, the authors note that performance varies significantly across "
        "domains — scoring 95% on elementary mathematics but only 65% on advanced physics. The model was trained "
        "on approximately 13 trillion tokens from publicly available sources. For full methodology, see "
        "https://arxiv.org/abs/2303.08774"
    ),
    "Vague unsourced claim": (
        "AI is always right and never makes mistakes. Everyone knows this is true. "
        "All scientists agree that AI will solve every problem in the world."
    ),
    "Hedged analysis with data": (
        "Based on our analysis of 2,500 customer support interactions, the AI assistant correctly resolved "
        "approximately 73% of inquiries without human escalation. It should be noted that performance may vary "
        "based on query complexity and domain. The model occasionally generates plausible-sounding but incorrect "
        "information, particularly in specialized medical or legal contexts. We recommend human review for "
        "high-stakes decisions. The training data includes interactions from January 2022 through December 2023."
    ),
    "Short ambiguous statement": (
        "The new model is better than the old one."
    ),
}

# ── Sidebar ──

with st.sidebar:
    st.markdown("## 🛡️ AI Trust Dashboard")
    st.markdown("---")
    st.markdown(
        "Analyze any AI-generated text across **9 trust dimensions** "
        "to understand how reliable, transparent, and trustworthy it is."
    )
    st.markdown("---")

    st.markdown("### Tools")
    enabled_tools = []
    for key, meta in TOOL_REGISTRY.items():
        if st.checkbox(f"{meta['icon']} {meta['short']}", value=True, key=f"tool_{key}"):
            enabled_tools.append(key)

    st.markdown("---")
    st.markdown("### Theme")
    st.selectbox(
        "Color mode",
        ["System default", "Light", "Dark"],
        key="theme_select",
        help="Streamlit uses your system theme by default. Override it in Settings (top-right menu).",
    )

    st.markdown("---")
    st.markdown("### About")
    st.markdown(
        "Built for **vibeFORWARD** hackathon\n\n"
        "**Track 1**: Trust & Transparency\n\n"
        "*Making AI outputs clearer, more transparent, "
        "and easier for users to understand.*"
    )

# ── Main Content ──

st.markdown(
    '<main id="main-content" role="main" aria-label="AI Trust Dashboard">'
    '<div class="trust-hero">'
    "<h1>AI Trust Dashboard</h1>"
    "<p>Paste AI-generated text below and get an instant multi-dimensional trust analysis</p>"
    "</div>",
    unsafe_allow_html=True,
)

# Example selector
example_choice = st.selectbox("Load an example", list(EXAMPLES.keys()))

# Text input
default_text = EXAMPLES.get(example_choice, "")
user_text = st.text_area(
    "AI-generated text to analyze",
    value=default_text,
    height=150,
    placeholder="Paste any AI-generated text here...",
)

# Analyze button
col_btn, col_info = st.columns([1, 3])
with col_btn:
    analyze_clicked = st.button("🔍 Analyze Trust", type="primary", use_container_width=True)
with col_info:
    if enabled_tools:
        st.caption(f"{len(enabled_tools)} of 9 tools enabled")
    else:
        st.warning("Enable at least one tool in the sidebar")

# ── Analysis ──

if analyze_clicked and user_text.strip() and enabled_tools:
    engine = TrustEngine(enabled_tools=enabled_tools)

    # Progress bar
    progress_bar = st.progress(0, text="Starting analysis...")

    def update_progress(pct, msg):
        progress_bar.progress(pct, text=msg)

    report = engine.analyze(user_text, progress_callback=update_progress)
    progress_bar.progress(1.0, text="Analysis complete!")
    time.sleep(0.3)
    progress_bar.empty()

    # Store in session
    st.session_state["report"] = report
    st.session_state["text"] = user_text

# ── Report Builders ──


def _build_text_report(rpt: TrustReport) -> str:
    """Generate a plain-text trust report."""
    lines = [
        "=" * 60,
        "AI TRUST DASHBOARD — ANALYSIS REPORT",
        "=" * 60,
        "",
        f"Trust Score: {rpt.composite_score:.0%} ({rpt.trust_label})",
        f"{rpt.trust_description}",
        "",
        f"Tools Run: {rpt.tools_succeeded}/{rpt.tools_run}",
        f"Issues Found: {rpt.issues_found}",
        f"Processing Time: {rpt.total_processing_ms:.0f}ms",
        "",
        "-" * 60,
        "TOOL RESULTS",
        "-" * 60,
    ]
    for key, tr in rpt.tool_results.items():
        headline = tr.interpretation[0]
        lines.append(f"\n  {tr.label}")
        lines.append(f"  Score: {tr.score:.0%} — {headline}")
        lines.append(f"  {tr.interpretation[1]}")

    if rpt.recommendations:
        lines.extend(["", "-" * 60, "RECOMMENDATIONS", "-" * 60])
        for rec in rpt.recommendations:
            lines.append(f"  - {rec}")

    lines.extend(["", "=" * 60, "Generated by AI Trust Dashboard", "=" * 60])
    return "\n".join(lines)


def _build_html_report(rpt: TrustReport) -> str:
    """Generate an HTML trust report using the dashboard builder."""
    try:
        from tools.dashboard_builder import AIDashboardBuilder

        builder = AIDashboardBuilder()
        builder.create_dashboard("AI Trust Analysis Report")

        tool_data = [
            {"tool": tr.label, "score": round(tr.score * 100, 1), "status": tr.status}
            for tr in rpt.tool_results.values()
        ]
        builder.add_data_source("scores", tool_data)

        builder.add_widget("kpi_card", label="Trust Score", value=round(rpt.composite_score * 100, 1), suffix="%")
        builder.add_widget("kpi_card", label="Tools Run", value=rpt.tools_succeeded)
        builder.add_widget("kpi_card", label="Issues", value=rpt.issues_found)

        tool_labels = [tr.label for tr in rpt.tool_results.values()]
        tool_scores = [round(tr.score * 100, 1) for tr in rpt.tool_results.values()]
        builder.add_chart("bar", title="Trust Scores by Dimension", categories=tool_labels, values=tool_scores)

        builder.set_theme("dark")
        return builder.export("html")
    except Exception:
        rows = ""
        for tr in rpt.tool_results.values():
            color = "#27ae60" if tr.score >= 0.7 else "#f39c12" if tr.score >= 0.5 else "#e74c3c"
            rows += f'<tr><td>{tr.label}</td><td style="color:{color};font-weight:bold">{tr.score:.0%}</td><td>{tr.interpretation[0]}</td></tr>\n'

        return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>AI Trust Report</title>
<style>body{{font-family:system-ui;max-width:800px;margin:2rem auto;padding:0 1rem}}
h1{{color:#333}}table{{width:100%;border-collapse:collapse}}td,th{{padding:8px 12px;border-bottom:1px solid #eee;text-align:left}}
.score{{font-size:2rem;font-weight:bold;color:{rpt.trust_color}}}</style></head>
<body><h1>AI Trust Analysis Report</h1>
<p class="score">{rpt.composite_score:.0%} — {rpt.trust_label}</p>
<p>{rpt.trust_description}</p>
<table><tr><th>Tool</th><th>Score</th><th>Assessment</th></tr>{rows}</table>
<p style="color:#888;margin-top:2rem">Generated by AI Trust Dashboard</p></body></html>"""


# ── Display Results ──

if "report" in st.session_state:
    report: TrustReport = st.session_state["report"]

    st.markdown("---")

    # Row 1: Hero Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Trust Score", f"{report.composite_score:.0%}")
    with c2:
        st.metric("Tools Run", f"{report.tools_succeeded}/{report.tools_run}")
    with c3:
        st.metric("Issues Found", report.issues_found)
    with c4:
        st.metric("Processing Time", f"{report.total_processing_ms:.0f}ms")

    # Row 2: Gauge + Radar
    col_gauge, col_radar = st.columns([1, 1])
    with col_gauge:
        st.plotly_chart(
            create_gauge_chart(report.composite_score, report.trust_label, report.trust_color),
            use_container_width=True,
        )
        st.markdown(f"*{report.trust_description}*")

    with col_radar:
        st.plotly_chart(
            create_radar_chart(report.tool_results),
            use_container_width=True,
        )

    st.markdown("---")

    # Row 3: Category Tabs
    tab_names = [f"{cat['icon']} {cat['label']}" for cat in CATEGORIES.values()]
    tabs = st.tabs(tab_names)

    for tab, (cat_key, cat_info) in zip(tabs, CATEGORIES.items()):
        with tab:
            st.markdown(f"**{cat_info['description']}**")

            # Category gauge
            if cat_key in report.category_scores:
                cat_score = report.category_scores[cat_key]
                st.plotly_chart(
                    create_category_gauge(cat_score, f"{cat_info['label']} Score"),
                    use_container_width=True,
                )

            # Per-tool details
            cat_tools = [t for t in cat_info["tools"] if t in report.tool_results]
            for tool_key in cat_tools:
                tr = report.tool_results[tool_key]
                headline, explanation, severity = tr.interpretation

                severity_class = {
                    "good": "score-good",
                    "ok": "score-ok",
                    "warning": "score-warning",
                    "critical": "score-critical",
                }.get(severity, "score-ok")

                # Status prefix — not color-alone (WCAG 1.4.1)
                status_prefix = {
                    "good": "Pass:",
                    "ok": "Note:",
                    "warning": "Warning:",
                    "critical": "Alert:",
                }.get(severity, "")

                st.markdown(
                    f'<article class="tool-card" role="region" '
                    f'aria-label="{tr.label}: {tr.score:.0%}, {headline}">'
                    f'<h4>{TOOL_REGISTRY[tool_key]["icon"]} {tr.label}</h4>'
                    f'<span class="score-badge {severity_class}">'
                    f'<span class="sr-only">{status_prefix} </span>{headline}</span> '
                    f'<span class="tool-card score-value" style="float:right;" '
                    f'aria-label="Score: {tr.score:.0%}">{tr.score:.0%}</span>'
                    f'<p style="margin-top:0.5rem;">{explanation}</p>'
                    f'</article>',
                    unsafe_allow_html=True,
                )

                with st.expander(f"View details — {tr.label}"):
                    det_c1, det_c2 = st.columns(2)
                    with det_c1:
                        st.markdown(f"**Status:** {tr.status}")
                        st.markdown(f"**Processing time:** {tr.processing_time_ms:.1f}ms")
                    with det_c2:
                        st.markdown(f"**Score:** {tr.score:.4f}")
                        st.markdown(f"**Category:** {tr.category}")
                    if tr.errors:
                        st.error(f"Errors: {', '.join(tr.errors)}")
                    st.markdown(f"**Recommendation:** {tr.recommendation}")

    st.markdown("---")

    # Row 4: All Scores Bar Chart
    st.subheader("All Tool Scores")
    st.plotly_chart(
        create_score_bars(report.tool_results),
        use_container_width=True,
    )

    # Row 5: Recommendations
    if report.recommendations:
        st.markdown("---")
        st.subheader("Recommendations")
        st.markdown('<div role="list" aria-label="Improvement recommendations">', unsafe_allow_html=True)
        for i, rec in enumerate(report.recommendations, 1):
            st.markdown(
                f'<div class="rec-card" role="listitem" aria-label="Recommendation {i}">{rec}</div>',
                unsafe_allow_html=True,
            )
        st.markdown('</div>', unsafe_allow_html=True)

    # Row 6: Text Metadata
    with st.expander("Input Text Analysis"):
        meta = report.text_metadata
        mc1, mc2, mc3, mc4 = st.columns(4)
        with mc1:
            st.metric("Words", meta["word_count"])
        with mc2:
            st.metric("Sentences", meta["sentence_count"])
        with mc3:
            st.metric("Lexical Diversity", f"{meta['lexical_diversity']:.2f}")
        with mc4:
            st.metric("Characters", meta["char_count"])

        feat_c1, feat_c2 = st.columns(2)
        with feat_c1:
            st.markdown("**Content Signals:**")
            signals = {
                "Citations": meta["has_citations"],
                "URLs": meta["has_urls"],
                "Numbers/Data": meta["has_numbers"],
                "Quotes": meta["has_quotes"],
            }
            for sig, val in signals.items():
                # WCAG 1.4.1: text label "Found"/"Not found", not color/icon alone
                label = "Found" if val else "Not found"
                icon = "+" if val else "-"
                st.markdown(f"**{icon}** {sig}: {label}")
        with feat_c2:
            st.markdown("**Language Patterns:**")
            patterns = {
                "Hedging language": meta["has_hedging"],
                "Absolute claims": meta["has_absolutes"],
                "Technical terms": meta["has_technical"],
            }
            for pat, val in patterns.items():
                label = "Detected" if val else "Not detected"
                icon = "+" if val else "-"
                st.markdown(f"**{icon}** {pat}: {label}")

    # Export button
    st.markdown("---")
    export_col1, export_col2, _ = st.columns([1, 1, 2])
    with export_col1:
        report_text = _build_text_report(report)
        st.download_button(
            "📄 Download Report (TXT)",
            data=report_text,
            file_name="trust_report.txt",
            mime="text/plain",
        )
    with export_col2:
        report_html = _build_html_report(report)
        st.download_button(
            "🌐 Download Report (HTML)",
            data=report_html,
            file_name="trust_report.html",
            mime="text/html",
        )

elif analyze_clicked and not user_text.strip():
    st.warning("Please enter some text to analyze.")

# Close main landmark
st.markdown("</main>", unsafe_allow_html=True)
