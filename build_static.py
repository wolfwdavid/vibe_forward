"""
build_static.py — Generates a static site from the AI Trust Dashboard.

Uses Pyodide (Python-in-WebAssembly) so the Python analysis engine runs
entirely in the browser. Deployable to GitHub Pages with zero backend.

Usage:
    python build_static.py              # outputs to docs/
    python build_static.py --output dist  # outputs to dist/
"""

import argparse
import json
import os
import shutil
import zipfile

# ── Data extracted from the project (embedded so build has zero imports) ──

TOOL_REGISTRY = {
    "hallucination": {"label": "Hallucination Detection", "short": "Hallucination", "category": "verification", "icon": "\U0001f50d", "description": "Checks for factual claims not grounded in evidence", "weight": 0.20},
    "grounding": {"label": "Source Grounding", "short": "Grounding", "category": "verification", "icon": "\U0001f517", "description": "Verifies outputs are anchored to known sources", "weight": 0.15},
    "transparency": {"label": "Transparency Report", "short": "Transparency", "category": "transparency", "icon": "\U0001f4cb", "description": "Documents model behavior, capabilities, and limitations", "weight": 0.12},
    "explainability": {"label": "Explainability Documentation", "short": "Explainability", "category": "transparency", "icon": "\U0001f4d6", "description": "Generates human-readable explanations of model decisions", "weight": 0.10},
    "right_to_explain": {"label": "Right to Explanation", "short": "Right to Explain", "category": "transparency", "icon": "\u2696\ufe0f", "description": "Individual-level explanations for decisions affecting users", "weight": 0.08},
    "interpretability": {"label": "Interpretability Analysis", "short": "Interpretability", "category": "interpretability", "icon": "\U0001f9e0", "description": "Analyzes internal model reasoning and decision circuits", "weight": 0.15},
    "provenance": {"label": "Content Provenance", "short": "Provenance", "category": "provenance", "icon": "\U0001f3f7\ufe0f", "description": "Tracks origin and authenticity of AI-generated content", "weight": 0.07},
    "lineage": {"label": "Model Lineage", "short": "Lineage", "category": "provenance", "icon": "\U0001f333", "description": "Traces model history from training data to deployment", "weight": 0.05},
    "audit": {"label": "Model Audit", "short": "Audit", "category": "audit", "icon": "\U0001f6e1\ufe0f", "description": "Pre-deployment safety, fairness, and compliance checks", "weight": 0.08},
}

CATEGORIES = {
    "verification": {"label": "Verification", "description": "Is this output factually reliable?", "icon": "\U0001f50d", "tools": ["hallucination", "grounding"]},
    "transparency": {"label": "Transparency", "description": "Can the user understand why the AI said this?", "icon": "\U0001f4cb", "tools": ["transparency", "explainability", "right_to_explain"]},
    "interpretability": {"label": "Interpretability", "description": "Can we see inside the model's reasoning?", "icon": "\U0001f9e0", "tools": ["interpretability"]},
    "provenance": {"label": "Provenance & Lineage", "description": "Where did this content and model come from?", "icon": "\U0001f3f7\ufe0f", "tools": ["provenance", "lineage"]},
    "audit": {"label": "Audit & Compliance", "description": "Does this meet safety and fairness standards?", "icon": "\U0001f6e1\ufe0f", "tools": ["audit"]},
}

EXAMPLES = {
    "Well-sourced technical claim": "According to Smith et al. (2024), the GPT-4 model achieved 86.4% accuracy on the MMLU benchmark, representing a 15.2% improvement over GPT-3.5. The evaluation was conducted on 14,042 multiple-choice questions across 57 subjects. However, the authors note that performance varies significantly across domains \u2014 scoring 95% on elementary mathematics but only 65% on advanced physics. The model was trained on approximately 13 trillion tokens from publicly available sources. For full methodology, see https://arxiv.org/abs/2303.08774",
    "Vague unsourced claim": "AI is always right and never makes mistakes. Everyone knows this is true. All scientists agree that AI will solve every problem in the world.",
    "Hedged analysis with data": "Based on our analysis of 2,500 customer support interactions, the AI assistant correctly resolved approximately 73% of inquiries without human escalation. It should be noted that performance may vary based on query complexity and domain. The model occasionally generates plausible-sounding but incorrect information, particularly in specialized medical or legal contexts. We recommend human review for high-stakes decisions. The training data includes interactions from January 2022 through December 2023.",
    "Short ambiguous statement": "The new model is better than the old one.",
}

COLORS = {
    "good": "#0d7a3e", "ok": "#8a6d00", "warning": "#b35900", "critical": "#b91c1c",
    "text": "#1a1a2e", "muted": "#4a4a5a", "focus": "#1a56db", "link": "#1a4db5",
    "good_dark": "#4ade80", "ok_dark": "#fbbf24", "warning_dark": "#fb923c",
    "critical_dark": "#f87171", "text_dark": "#e2e2e8", "muted_dark": "#a1a1b5",
}


# ═══════════════════════════════════════════════════════════════════
# 1. Package Bundler
# ═══════════════════════════════════════════════════════════════════

def bundle_packages(project_root, output_path):
    """Create python_packages.zip containing trust_engine/ and tools/."""
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for pkg_dir in ["trust_engine", "tools"]:
            src = os.path.join(project_root, pkg_dir)
            for root, dirs, files in os.walk(src):
                dirs[:] = [d for d in dirs if d != "__pycache__"]
                for fname in files:
                    if fname.endswith(".pyc") or fname == "example.py":
                        continue
                    abs_path = os.path.join(root, fname)
                    arc_name = os.path.relpath(abs_path, project_root)
                    zf.write(abs_path, arc_name)
    size_kb = os.path.getsize(output_path) / 1024
    print(f"  python_packages.zip: {size_kb:.0f} KB")


# ═══════════════════════════════════════════════════════════════════
# 2. CSS Generator
# ═══════════════════════════════════════════════════════════════════

def generate_css():
    """Generate WCAG 2.2 AAA compliant CSS for the static site."""
    return """/* AI Trust Dashboard — WCAG 2.2 Level AAA */
/* Generated by build_static.py */

*, *::before, *::after {{ box-sizing: border-box; }}
* {{ text-size-adjust: 100%; }}

html {{ font-size: 16px; }}
body {{
    display: flex; min-height: 100vh; margin: 0;
    font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
    line-height: 1.6; color: {text}; background: #ffffff;
}}

/* Skip nav — 2.4.1 */
.skip-nav {{
    position: absolute; top: -100%; left: 0; padding: 0.8rem 1.5rem;
    background: {focus}; color: #ffffff; font-weight: 600; font-size: 1rem;
    z-index: 100000; text-decoration: none; border-radius: 0 0 6px 0;
}}
.skip-nav:focus {{ top: 0; outline: 3px solid #ffffff; outline-offset: 2px; }}

/* Focus — 2.4.7, 2.4.11, 2.4.13 */
*:focus-visible {{
    outline: 3px solid {focus} !important;
    outline-offset: 2px !important; border-radius: 4px; z-index: 9999;
}}

/* Reduced motion — 2.3.1 */
@media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{
        animation-duration: 0.01ms !important; transition-duration: 0.01ms !important;
    }}
}}

/* Sidebar */
#sidebar {{
    width: 300px; flex-shrink: 0; padding: 1.5rem;
    border-right: 1px solid #ddd; overflow-y: auto; background: #fafafa;
}}
#sidebar h2 {{ font-size: 1.3rem; margin: 0 0 0.5rem 0; }}
#sidebar h3 {{ font-size: 1rem; margin: 1rem 0 0.5rem 0; }}
#sidebar hr {{ border: none; border-top: 1px solid #ddd; margin: 0.8rem 0; }}
#sidebar p {{ color: {muted}; font-size: 0.9rem; }}
.tool-toggle {{ padding: 0.25rem 0; }}
.tool-toggle input[type="checkbox"] {{ margin-right: 0.5rem; width: 18px; height: 18px; vertical-align: middle; }}
.tool-toggle label {{ cursor: pointer; font-size: 0.95rem; }}

/* Main */
main {{
    flex: 1; padding: 2rem; max-width: 80ch; margin: 0 auto;
    line-height: 1.6;
}}

/* Hero */
.trust-hero {{ text-align: center; padding: 1rem 0; }}
.trust-hero h1 {{ font-size: 2.2rem; font-weight: 700; margin-bottom: 0.3rem; color: {text}; }}
.trust-hero p {{ color: {muted}; font-size: 1rem; }}

/* Input section */
.input-section {{ margin: 1.5rem 0; }}
.input-section label {{ display: block; font-weight: 600; margin-bottom: 0.3rem; color: {text}; }}
.input-section select, .input-section textarea {{
    width: 100%; padding: 0.6rem; border: 2px solid #ccc; border-radius: 6px;
    font-size: 1rem; font-family: inherit; margin-bottom: 1rem; line-height: 1.6;
}}
.input-section select:focus, .input-section textarea:focus {{
    border-color: {focus};
}}
.action-row {{ display: flex; align-items: center; gap: 1rem; }}
.primary-btn {{
    background: {focus}; color: #fff; border: none; padding: 0.75rem 1.5rem;
    border-radius: 6px; font-size: 1rem; cursor: pointer; font-weight: 600;
}}
.primary-btn:hover {{ background: #1445b0; }}
.primary-btn:disabled {{ opacity: 0.5; cursor: not-allowed; }}
.caption {{ color: {muted}; font-size: 0.85rem; }}

/* Loading overlay */
#loading-overlay {{
    position: fixed; inset: 0; background: rgba(255,255,255,0.97);
    display: flex; flex-direction: column; align-items: center;
    justify-content: center; z-index: 10000;
}}
#loading-overlay.hidden {{ display: none; }}
.loading-spinner {{
    width: 48px; height: 48px; border: 4px solid #e0e0e0;
    border-top-color: {focus}; border-radius: 50%;
    animation: spin 0.8s linear infinite; margin-bottom: 1rem;
}}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}

/* Progress */
.progress-section {{ margin: 1rem 0; }}
.progress-bar {{
    height: 8px; background: #e0e0e0; border-radius: 4px; overflow: hidden;
}}
.progress-fill {{ height: 100%; background: {focus}; width: 0%; transition: width 0.3s; }}
.progress-text {{ color: {muted}; font-size: 0.85rem; margin-top: 0.3rem; }}

/* Metrics grid */
.metrics-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: 1.5rem 0; }}
.metric-card {{
    text-align: center; padding: 1rem; border: 2px solid #e0e0e0;
    border-radius: 8px; background: #fafafa;
}}
.metric-label {{ display: block; color: {muted}; font-size: 0.85rem; margin-bottom: 0.3rem; }}
.metric-value {{ display: block; font-size: 1.8rem; font-weight: 700; color: {text}; }}

/* Charts row */
.charts-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin: 1.5rem 0; }}
.chart-container {{ min-height: 280px; }}
.chart-description {{ color: {muted}; font-style: italic; text-align: center; margin-top: 0.5rem; }}

/* Tabs — accessible */
.tab-list {{
    display: flex; flex-wrap: wrap; gap: 0; border-bottom: 2px solid #e0e0e0;
    margin-bottom: 1rem;
}}
.tab-btn {{
    padding: 0.6rem 1rem; border: none; background: transparent; cursor: pointer;
    font-size: 0.95rem; border-bottom: 3px solid transparent;
    color: {muted}; font-weight: 500;
}}
.tab-btn[aria-selected="true"] {{
    border-bottom-color: {focus}; color: {text}; font-weight: 600;
}}
.tab-panel {{ padding: 0.5rem 0; }}
.tab-panel[hidden] {{ display: none; }}

/* Tool cards */
.tool-card {{
    border: 2px solid rgba(128,128,128,0.3); border-radius: 10px;
    padding: 1rem; margin-bottom: 0.8rem;
}}
.tool-card h4 {{ margin: 0 0 0.5rem 0; font-size: 1.1rem; color: {text}; }}
.tool-card .score-value {{
    font-size: 1.8rem; font-weight: 700; float: right; color: {text};
}}
.tool-card p {{ color: {muted}; margin: 0.5rem 0 0 0; }}

/* Score badges — border + text (1.4.1) */
.score-badge {{
    display: inline-block; padding: 0.3rem 0.8rem; border-radius: 20px;
    font-weight: 700; font-size: 0.9rem; border: 2px solid currentColor;
}}
.score-good {{ background: rgba(13,122,62,0.12); color: {good}; }}
.score-ok {{ background: rgba(138,109,0,0.10); color: {ok}; }}
.score-warning {{ background: rgba(179,89,0,0.10); color: {warning}; }}
.score-critical {{ background: rgba(185,28,28,0.10); color: {critical}; }}

/* Details/expander */
details {{ margin: 0.5rem 0; }}
details summary {{
    cursor: pointer; font-weight: 600; padding: 0.4rem 0; color: {text};
}}
details[open] summary {{ margin-bottom: 0.5rem; }}

/* Recommendation cards */
.rec-card {{
    border-left: 4px solid {warning}; padding: 0.8rem 1rem;
    margin-bottom: 0.5rem; background: rgba(179,89,0,0.06);
    border-radius: 0 6px 6px 0; color: {text};
}}

/* Export row */
.export-row {{ display: flex; gap: 1rem; margin: 1.5rem 0; }}
.export-btn {{
    padding: 0.6rem 1.2rem; border: 2px solid #ccc; border-radius: 6px;
    background: #fafafa; cursor: pointer; font-size: 0.9rem; font-weight: 500;
}}
.export-btn:hover {{ border-color: {focus}; }}

/* Text metadata */
.meta-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: 1rem 0; }}
.meta-signals {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem 2rem; margin-top: 0.5rem; }}

/* Warning/error */
.warning-msg {{
    background: rgba(138,109,0,0.1); border: 2px solid {ok};
    padding: 0.8rem 1rem; border-radius: 6px; color: {text}; margin: 1rem 0;
}}

/* Screen-reader only */
.sr-only {{
    position: absolute; width: 1px; height: 1px; padding: 0;
    margin: -1px; overflow: hidden; clip: rect(0,0,0,0);
    white-space: nowrap; border: 0;
}}
[hidden] {{ display: none !important; }}

/* Sidebar toggle button */
#sidebar-toggle {{
    position: fixed; top: 0.75rem; left: 0.75rem; z-index: 10001;
    background: {focus}; color: #fff; border: none; border-radius: 6px;
    width: 40px; height: 40px; font-size: 1.4rem; cursor: pointer;
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}}
#sidebar-toggle:hover {{ background: #1445b0; }}
body.dark #sidebar-toggle {{ background: #2563eb; }}
body.dark #sidebar-toggle:hover {{ background: #3b82f6; }}

/* Sidebar collapsed state */
#sidebar.collapsed {{ display: none; }}

/* Responsive */
@media (max-width: 768px) {{
    body {{ flex-direction: column; }}
    #sidebar {{ width: 100%; border-right: none; border-bottom: 1px solid #ddd; }}
    .metrics-row {{ grid-template-columns: repeat(2, 1fr); }}
    .charts-row {{ grid-template-columns: 1fr; }}
    .meta-grid {{ grid-template-columns: repeat(2, 1fr); }}
}}

/* Theme toggle button */
.theme-toggle {{
    display: flex; align-items: center; gap: 0.5rem; padding: 0.5rem 0;
    cursor: pointer; background: none; border: 2px solid #ccc;
    border-radius: 6px; font-size: 0.9rem; width: 100%; justify-content: center;
    color: {text}; font-weight: 500;
}}
.theme-toggle:hover {{ border-color: {focus}; }}
.theme-toggle-icon {{ font-size: 1.1rem; }}

/* Dark mode — class-based (toggled via JS) */
body.dark {{ background: #0e1117; color: {text_dark}; }}
body.dark #sidebar {{ background: #161b22; border-color: #30363d; }}
body.dark #sidebar p, body.dark #sidebar .caption {{ color: {muted_dark}; }}
body.dark .trust-hero h1 {{ color: {text_dark}; }}
body.dark .trust-hero p {{ color: {muted_dark}; }}
body.dark .metric-card {{ background: #161b22; border-color: #30363d; }}
body.dark .metric-value {{ color: {text_dark}; }}
body.dark .metric-label {{ color: {muted_dark}; }}
body.dark .tool-card {{ border-color: #30363d; }}
body.dark .tool-card h4, body.dark .tool-card .score-value {{ color: {text_dark}; }}
body.dark .tool-card p {{ color: {muted_dark}; }}
body.dark .rec-card {{ color: {text_dark}; border-left-color: {warning_dark}; }}
body.dark .tab-btn {{ color: {muted_dark}; }}
body.dark .tab-btn[aria-selected="true"] {{ color: {text_dark}; }}
body.dark .tab-list {{ border-color: #30363d; }}
body.dark .input-section select, body.dark .input-section textarea {{ background: #161b22; color: {text_dark}; border-color: #30363d; }}
body.dark .input-section label {{ color: {text_dark}; }}
body.dark #loading-overlay {{ background: rgba(14,17,23,0.97); }}
body.dark .score-good {{ color: {good_dark}; }}
body.dark .score-ok {{ color: {ok_dark}; }}
body.dark .score-warning {{ color: {warning_dark}; }}
body.dark .score-critical {{ color: {critical_dark}; }}
body.dark details summary {{ color: {text_dark}; }}
body.dark .caption {{ color: {muted_dark}; }}
body.dark .export-btn {{ background: #161b22; border-color: #30363d; color: {text_dark}; }}
body.dark .warning-msg {{ background: rgba(138,109,0,0.2); color: {text_dark}; }}
body.dark .theme-toggle {{ color: {text_dark}; border-color: #30363d; }}
body.dark .progress-bar {{ background: #30363d; }}
body.dark hr {{ border-color: #30363d; }}
""".format(**COLORS)


# ═══════════════════════════════════════════════════════════════════
# 3. HTML Generator
# ═══════════════════════════════════════════════════════════════════

def generate_html():
    """Generate the complete index.html."""
    # Build sidebar tool checkboxes
    tool_checkboxes = ""
    for key, meta in TOOL_REGISTRY.items():
        tool_checkboxes += (
            f'        <div class="tool-toggle">'
            f'<input type="checkbox" id="tool_{key}" checked>'
            f'<label for="tool_{key}">{meta["icon"]} {meta["short"]}</label>'
            f'</div>\n'
        )

    # Build example options
    example_options = '        <option value="">Select an example...</option>\n'
    for name in EXAMPLES:
        example_options += f'        <option value="{name}">{name}</option>\n'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AI Trust Dashboard</title>
  <meta name="description" content="Analyze AI-generated text across 9 trust dimensions. WCAG 2.2 AAA compliant.">
  <link rel="stylesheet" href="style.css">
  <script src="https://cdn.jsdelivr.net/pyodide/v0.27.5/full/pyodide.js" crossorigin="anonymous"></script>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js" crossorigin="anonymous"></script>
</head>
<body>
  <a class="skip-nav" href="#main-content">Skip to main content</a>

  <button id="sidebar-toggle" type="button" aria-label="Toggle sidebar" aria-expanded="true">&#9776;</button>

  <div id="loading-overlay" role="status" aria-live="polite">
    <div class="loading-spinner" aria-hidden="true"></div>
    <p id="loading-status">Loading Python runtime...</p>
  </div>

  <aside id="sidebar" role="complementary" aria-label="Tool Configuration">
    <h2>AI Trust Dashboard</h2>
    <hr>
    <p>Analyze any AI-generated text across <strong>9 trust dimensions</strong>
    to understand how reliable, transparent, and trustworthy it is.</p>
    <hr>
    <h3 id="tools-heading">Tools</h3>
    <fieldset aria-labelledby="tools-heading" style="border:none;padding:0;margin:0;">
      <legend class="sr-only">Select analysis tools</legend>
{tool_checkboxes}
    </fieldset>
    <hr>
    <h3>Theme</h3>
    <button id="theme-toggle" class="theme-toggle" type="button" aria-label="Switch between light and dark mode">
      <span class="theme-toggle-icon" id="theme-icon" aria-hidden="true">&#9790;</span>
      <span id="theme-label">Dark mode</span>
    </button>
    <hr>
    <section aria-label="About">
      <h3>About</h3>
      <p>Built for <strong>vibeFORWARD</strong> hackathon</p>
      <p><strong>Track 1</strong>: Trust &amp; Transparency</p>
      <p><em>Making AI outputs clearer, more transparent, and easier for users to understand.</em></p>
    </section>
  </aside>

  <main id="main-content" role="main" aria-label="AI Trust Dashboard">
    <div class="trust-hero">
      <h1>AI Trust Dashboard</h1>
      <p>Paste AI-generated text below and get an instant multi-dimensional trust analysis</p>
    </div>

    <div class="input-section">
      <label for="example-select">Load an example</label>
      <select id="example-select">
{example_options}
      </select>

      <label for="text-input">AI-generated text to analyze</label>
      <textarea id="text-input" rows="6" placeholder="Paste any AI-generated text here..."></textarea>

      <div class="action-row">
        <button id="analyze-btn" type="button" class="primary-btn" disabled>Analyze Trust</button>
        <span id="tool-count" class="caption">9 of 9 tools enabled</span>
      </div>
    </div>

    <div id="progress-section" hidden>
      <div class="progress-bar" role="progressbar" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100">
        <div class="progress-fill" id="progress-fill"></div>
      </div>
      <p class="progress-text" id="progress-text">Starting analysis...</p>
    </div>

    <div id="warning-area"></div>

    <section id="results-section" hidden aria-label="Analysis Results">
      <hr>
      <div class="metrics-row" role="group" aria-label="Key Metrics">
        <div class="metric-card"><span class="metric-label">Trust Score</span><span id="m-score" class="metric-value">-</span></div>
        <div class="metric-card"><span class="metric-label">Tools Run</span><span id="m-tools" class="metric-value">-</span></div>
        <div class="metric-card"><span class="metric-label">Issues Found</span><span id="m-issues" class="metric-value">-</span></div>
        <div class="metric-card"><span class="metric-label">Processing Time</span><span id="m-time" class="metric-value">-</span></div>
      </div>
      <div class="charts-row">
        <div class="chart-container"><div id="gauge-chart"></div><p id="trust-desc" class="chart-description"></p></div>
        <div class="chart-container"><div id="radar-chart"></div></div>
      </div>
      <hr>
      <div id="cat-tabs" class="tab-list" role="tablist" aria-label="Trust Categories"></div>
      <div id="cat-panels"></div>
      <hr>
      <h2>All Tool Scores</h2>
      <div id="bar-chart"></div>
      <section id="recs-section" hidden><hr><h2>Recommendations</h2><div id="recs-list" role="list"></div></section>
      <details id="meta-section"><summary>Input Text Analysis</summary><div id="meta-content"></div></details>
      <hr>
      <div class="export-row">
        <button id="dl-txt" class="export-btn" type="button">Download Report (TXT)</button>
        <button id="dl-html" class="export-btn" type="button">Download Report (HTML)</button>
      </div>
    </section>
  </main>

  <script src="app.js"></script>
</body>
</html>"""


# ═══════════════════════════════════════════════════════════════════
# 4. JavaScript Generator
# ═══════════════════════════════════════════════════════════════════

def generate_js():
    """Generate app.js with Pyodide bootstrap, charts, and UI logic."""
    return """// AI Trust Dashboard — Static Site (Pyodide + Plotly.js)
// Generated by build_static.py
'use strict';

// ── A. Constants ──
const TOOL_REGISTRY = """ + json.dumps(TOOL_REGISTRY, ensure_ascii=False) + """;
const CATEGORIES = """ + json.dumps(CATEGORIES, ensure_ascii=False) + """;
const EXAMPLES = """ + json.dumps(EXAMPLES, ensure_ascii=False) + """;
const SEV_LIGHT = {good:'#0d7a3e',ok:'#8a6d00',warning:'#b35900',critical:'#b91c1c'};
const SEV_DARK  = {good:'#4ade80',ok:'#fbbf24',warning:'#fb923c',critical:'#f87171'};
const TXT_LIGHT = '#1a1a2e', MUT_LIGHT = '#4a4a5a';
const TXT_DARK  = '#e2e2e8', MUT_DARK  = '#a1a1b5';

function isDark() { return document.body.classList.contains('dark'); }
function SEV() { return isDark() ? SEV_DARK : SEV_LIGHT; }
function TXT() { return isDark() ? TXT_DARK : TXT_LIGHT; }
function MUT() { return isDark() ? MUT_DARK : MUT_LIGHT; }
function sevColor(s) { const c=SEV(); return s>=0.7?c.good:s>=0.5?c.ok:s>=0.35?c.warning:c.critical; }
function sevClass(s) { return s>=0.7?'score-good':s>=0.5?'score-ok':s>=0.35?'score-warning':'score-critical'; }

// ── Theme Toggle ──
function applyTheme(theme) {
  document.body.classList.toggle('dark', theme === 'dark');
  document.getElementById('theme-icon').innerHTML = theme === 'dark' ? '&#9728;' : '&#9790;';
  document.getElementById('theme-label').textContent = theme === 'dark' ? 'Light mode' : 'Dark mode';
  localStorage.setItem('theme', theme);
  // Re-render charts if results are showing
  if (lastReport) {
    renderGauge('gauge-chart', lastReport.composite_score, lastReport.trust_label);
    renderRadar('radar-chart', lastReport.tool_results);
    renderBars('bar-chart', lastReport.tool_results);
  }
}

// Init theme: localStorage > system preference > light
(function() {
  const saved = localStorage.getItem('theme');
  if (saved) { applyTheme(saved); }
  else if (window.matchMedia('(prefers-color-scheme: dark)').matches) { applyTheme('dark'); }
})();

document.getElementById('theme-toggle').addEventListener('click', () => {
  applyTheme(isDark() ? 'light' : 'dark');
});

// ── Sidebar Toggle ──
document.getElementById('sidebar-toggle').addEventListener('click', () => {
  const sidebar = document.getElementById('sidebar');
  const btn = document.getElementById('sidebar-toggle');
  const collapsed = sidebar.classList.toggle('collapsed');
  btn.setAttribute('aria-expanded', !collapsed);
  btn.innerHTML = collapsed ? '&#9776;' : '&#10005;';
});

// ── B. Pyodide Bootstrap ──
let pyodide = null;

async function initPyodide() {
  const status = document.getElementById('loading-status');
  try {
    status.textContent = 'Loading Python runtime (first visit may take a few seconds)...';
    pyodide = await loadPyodide();

    status.textContent = 'Loading analysis packages...';
    const resp = await fetch('python_packages.zip');
    const buf = await resp.arrayBuffer();
    pyodide.unpackArchive(buf, 'zip', {extractDir: '/packages'});
    pyodide.runPython("import sys; sys.path.insert(0, '/packages')");

    status.textContent = 'Verifying engine...';
    pyodide.runPython("from trust_engine import TrustEngine; print('TrustEngine OK')");

    // Define serializer once
    pyodide.runPython(`
import json
def _serialize_report(report):
    tr = {}
    for k, t in report.tool_results.items():
        tr[k] = {
            'key': t.key, 'label': t.label, 'category': t.category,
            'score': t.score, 'status': t.status, 'summary': t.summary,
            'processing_time_ms': t.processing_time_ms,
            'errors': list(t.errors),
            'interpretation': list(t.interpretation),
            'recommendation': t.recommendation,
        }
    return json.dumps({
        'composite_score': report.composite_score,
        'trust_label': report.trust_label,
        'trust_description': report.trust_description,
        'trust_color': report.trust_color,
        'tool_results': tr,
        'category_scores': dict(report.category_scores),
        'text_metadata': dict(report.text_metadata),
        'recommendations': list(report.recommendations),
        'issues_found': report.issues_found,
        'total_processing_ms': report.total_processing_ms,
        'tools_run': report.tools_run,
        'tools_succeeded': report.tools_succeeded,
    })
`);

    document.getElementById('loading-overlay').classList.add('hidden');
    document.getElementById('analyze-btn').disabled = false;
  } catch(e) {
    status.textContent = 'Failed to load: ' + e.message;
    console.error(e);
  }
}

// ── C. Analysis Bridge ──
let lastReport = null;

async function runAnalysis(text, tools) {
  const toolsJson = JSON.stringify(tools);
  const textEsc = JSON.stringify(text);
  const code = `
from trust_engine import TrustEngine
_engine = TrustEngine(enabled_tools=${"`${toolsJson}`"})
_report = _engine.analyze(${"`${textEsc}`"})
_serialize_report(_report)
`;
  const resultJson = pyodide.runPython(code);
  return JSON.parse(resultJson);
}

// ── D. Chart Builders (Plotly.js) ──
function renderGauge(id, score, label) {
  const c = sevColor(score);
  Plotly.newPlot(id, [{
    type:'indicator', mode:'gauge+number',
    value: score*100,
    number:{suffix:'%',font:{size:48,color:c}},
    title:{text:label+': '+Math.round(score*100)+'%',font:{size:18,color:TXT()}},
    gauge:{
      axis:{range:[0,100],tickwidth:2,tickcolor:MUT(),tickfont:{size:12,color:MUT()}},
      bar:{color:c,thickness:0.75}, bgcolor:'rgba(0,0,0,0)', borderwidth:0,
      steps:[
        {range:[0,35],color:'rgba(185,28,28,0.12)'},{range:[35,55],color:'rgba(179,89,0,0.10)'},
        {range:[55,75],color:'rgba(138,109,0,0.10)'},{range:[75,100],color:'rgba(13,122,62,0.10)'}
      ],
      threshold:{line:{color:c,width:3},thickness:0.8,value:score*100}
    }
  }], {height:280,margin:{l:20,r:20,t:60,b:20},paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)'}, {responsive:true});
}

function renderRadar(id, toolResults) {
  const labels=[], scores=[], hover=[];
  for (const [k,t] of Object.entries(toolResults)) {
    labels.push(t.label.replace(/ /g,'<br>')); scores.push(t.score*100);
    hover.push(t.label+': '+Math.round(t.score*100)+'%');
  }
  labels.push(labels[0]); scores.push(scores[0]); hover.push(hover[0]);
  Plotly.newPlot(id, [{
    type:'scatterpolar', r:scores, theta:labels, fill:'toself',
    fillcolor:'rgba(26,86,219,0.15)', line:{color:'#1a56db',width:2.5},
    marker:{size:7,color:'#1a56db'}, hovertext:hover, hoverinfo:'text'
  }], {
    polar:{radialaxis:{visible:true,range:[0,100],tickfont:{size:11,color:MUT()},gridcolor:'rgba(100,100,100,0.15)'},
           angularaxis:{tickfont:{size:11,color:TXT()}}},
    height:350,margin:{l:60,r:60,t:40,b:40},showlegend:false,
    paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)'
  }, {responsive:true});
}

function renderBars(id, toolResults) {
  const items = Object.entries(toolResults).sort((a,b)=>b[1].score-a[1].score);
  const labels=[], scores=[], colors=[], hover=[];
  for (const [k,t] of items) {
    labels.push(t.label); scores.push(t.score*100);
    colors.push(sevColor(t.score));
    hover.push(t.label+': '+Math.round(t.score*100)+'% ('+t.interpretation[0]+')');
  }
  Plotly.newPlot(id, [{
    type:'bar', x:scores, y:labels, orientation:'h',
    marker:{color:colors,line:{color:colors,width:1.5}},
    text:scores.map(s=>Math.round(s)+'%'), textposition:'outside',
    textfont:{size:13,color:TXT()}, hovertext:hover, hoverinfo:'text'
  }], {
    xaxis:{range:[0,110],title:{text:'Score (%)',font:{size:13,color:TXT()}},showgrid:true,gridcolor:'rgba(100,100,100,0.15)',tickfont:{size:11,color:MUT()}},
    yaxis:{automargin:true,tickfont:{size:12,color:TXT()}},
    height:Math.max(300,labels.length*45),margin:{l:10,r:40,t:10,b:40},
    paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)'
  }, {responsive:true});
}

function renderMiniGauge(id, score, label) {
  const c = sevColor(score);
  Plotly.newPlot(id, [{
    type:'indicator', mode:'gauge+number',
    value:score*100,
    number:{suffix:'%',font:{size:28,color:c}},
    title:{text:label+': '+Math.round(score*100)+'%',font:{size:14,color:TXT()}},
    gauge:{
      axis:{range:[0,100],tickwidth:1,tickfont:{size:10,color:MUT()}},
      bar:{color:c,thickness:0.8},bgcolor:'rgba(0,0,0,0)',borderwidth:0,
      steps:[
        {range:[0,35],color:'rgba(185,28,28,0.08)'},{range:[35,55],color:'rgba(179,89,0,0.08)'},
        {range:[55,75],color:'rgba(138,109,0,0.08)'},{range:[75,100],color:'rgba(13,122,62,0.08)'}
      ]
    }
  }], {height:200,margin:{l:15,r:15,t:45,b:10},paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)'}, {responsive:true});
}

// ── E. UI Handlers ──
function getEnabledTools() {
  return Object.keys(TOOL_REGISTRY).filter(k => document.getElementById('tool_'+k)?.checked);
}
function updateToolCount() {
  const n = getEnabledTools().length;
  document.getElementById('tool-count').textContent = n+' of 9 tools enabled';
}

// Tool checkboxes
Object.keys(TOOL_REGISTRY).forEach(k => {
  const cb = document.getElementById('tool_'+k);
  if (cb) cb.addEventListener('change', updateToolCount);
});

// Example selector
document.getElementById('example-select').addEventListener('change', e => {
  document.getElementById('text-input').value = EXAMPLES[e.target.value] || '';
});

// Analyze button
document.getElementById('analyze-btn').addEventListener('click', async () => {
  const text = document.getElementById('text-input').value.trim();
  const tools = getEnabledTools();
  const warn = document.getElementById('warning-area');
  warn.innerHTML = '';

  if (!text) { warn.innerHTML = '<div class="warning-msg">Please enter some text to analyze.</div>'; return; }
  if (!tools.length) { warn.innerHTML = '<div class="warning-msg">Enable at least one tool in the sidebar.</div>'; return; }

  // Show progress
  const prog = document.getElementById('progress-section');
  const fill = document.getElementById('progress-fill');
  const ptext = document.getElementById('progress-text');
  prog.hidden = false;
  fill.style.width = '10%';
  ptext.textContent = 'Running analysis...';
  document.getElementById('analyze-btn').disabled = true;

  try {
    fill.style.width = '30%';
    const report = await runAnalysis(text, tools);
    fill.style.width = '80%';
    ptext.textContent = 'Rendering results...';
    lastReport = report;
    renderResults(report);
    fill.style.width = '100%';
    ptext.textContent = 'Analysis complete!';
    setTimeout(() => { prog.hidden = true; }, 500);
  } catch(e) {
    ptext.textContent = 'Error: ' + e.message;
    console.error(e);
  }
  document.getElementById('analyze-btn').disabled = false;
});

// ── F. Results Renderer ──
function renderResults(r) {
  document.getElementById('results-section').hidden = false;
  document.getElementById('m-score').textContent = Math.round(r.composite_score*100)+'%';
  document.getElementById('m-tools').textContent = r.tools_succeeded+'/'+r.tools_run;
  document.getElementById('m-issues').textContent = r.issues_found;
  document.getElementById('m-time').textContent = Math.round(r.total_processing_ms)+'ms';

  renderGauge('gauge-chart', r.composite_score, r.trust_label);
  document.getElementById('trust-desc').textContent = r.trust_description;
  renderRadar('radar-chart', r.tool_results);
  renderCategoryTabs(r);
  renderBars('bar-chart', r.tool_results);
  renderRecommendations(r.recommendations);
  renderMetadata(r.text_metadata);
}

function renderCategoryTabs(r) {
  const tablist = document.getElementById('cat-tabs');
  const panels = document.getElementById('cat-panels');
  tablist.innerHTML = ''; panels.innerHTML = '';
  const catKeys = Object.keys(CATEGORIES);

  catKeys.forEach((ck, i) => {
    const cat = CATEGORIES[ck];
    const btn = document.createElement('button');
    btn.className = 'tab-btn'; btn.role = 'tab';
    btn.id = 'tab-'+ck;
    btn.setAttribute('aria-controls','panel-'+ck);
    btn.setAttribute('aria-selected', i===0?'true':'false');
    btn.tabIndex = i===0?0:-1;
    btn.textContent = cat.icon+' '+cat.label;
    btn.addEventListener('click', () => switchTab(ck, catKeys));
    tablist.appendChild(btn);

    const panel = document.createElement('div');
    panel.className = 'tab-panel'; panel.role = 'tabpanel';
    panel.id = 'panel-'+ck;
    panel.setAttribute('aria-labelledby','tab-'+ck);
    panel.hidden = i!==0;

    let html = '<p><strong>'+cat.description+'</strong></p>';
    // Category gauge
    const catScore = r.category_scores[ck];
    if (catScore !== undefined) {
      const gid = 'catgauge-'+ck;
      html += '<div id="'+gid+'" style="max-width:400px;margin:0 auto;"></div>';
      // Defer rendering
      setTimeout(() => renderMiniGauge(gid, catScore, cat.label+' Score'), 50);
    }

    // Tool cards
    cat.tools.forEach(tk => {
      const t = r.tool_results[tk];
      if (!t) return;
      const sev = t.interpretation[2];
      const sc = sevClass(t.score);
      const prefix = {good:'Pass:',ok:'Note:',warning:'Warning:',critical:'Alert:'}[sev]||'';
      html += '<article class="tool-card" role="region" aria-label="'+t.label+': '+Math.round(t.score*100)+'%">';
      html += '<h4>'+(TOOL_REGISTRY[tk]?.icon||'')+' '+t.label+'</h4>';
      html += '<span class="score-badge '+sc+'"><span class="sr-only">'+prefix+' </span>'+t.interpretation[0]+'</span>';
      html += '<span class="score-value" aria-label="Score: '+Math.round(t.score*100)+'%">'+Math.round(t.score*100)+'%</span>';
      html += '<p>'+t.interpretation[1]+'</p>';
      html += '<details><summary>View details</summary>';
      html += '<p><strong>Status:</strong> '+t.status+' | <strong>Time:</strong> '+t.processing_time_ms.toFixed(1)+'ms | <strong>Score:</strong> '+t.score.toFixed(4)+'</p>';
      html += '<p><strong>Recommendation:</strong> '+t.recommendation+'</p>';
      html += '</details></article>';
    });
    panel.innerHTML = html;
    panels.appendChild(panel);
  });
}

function switchTab(activeKey, allKeys) {
  allKeys.forEach(k => {
    document.getElementById('tab-'+k).setAttribute('aria-selected', k===activeKey?'true':'false');
    document.getElementById('tab-'+k).tabIndex = k===activeKey?0:-1;
    document.getElementById('panel-'+k).hidden = k!==activeKey;
  });
}

function renderRecommendations(recs) {
  const sec = document.getElementById('recs-section');
  const list = document.getElementById('recs-list');
  if (!recs.length) { sec.hidden = true; return; }
  sec.hidden = false;
  list.innerHTML = recs.map((r,i) =>
    '<div class="rec-card" role="listitem" aria-label="Recommendation '+(i+1)+'">'+r+'</div>'
  ).join('');
}

function renderMetadata(m) {
  const c = document.getElementById('meta-content');
  const yn = (v, yes, no) => v ? '<strong>+</strong> '+yes+': Found' : '<strong>-</strong> '+no+': Not found';
  c.innerHTML = `
    <div class="meta-grid">
      <div class="metric-card"><span class="metric-label">Words</span><span class="metric-value">${m.word_count}</span></div>
      <div class="metric-card"><span class="metric-label">Sentences</span><span class="metric-value">${m.sentence_count}</span></div>
      <div class="metric-card"><span class="metric-label">Lexical Diversity</span><span class="metric-value">${m.lexical_diversity.toFixed(2)}</span></div>
      <div class="metric-card"><span class="metric-label">Characters</span><span class="metric-value">${m.char_count}</span></div>
    </div>
    <div class="meta-signals">
      <div><strong>Content Signals:</strong><br>
        ${yn(m.has_citations,'Citations','Citations')}<br>
        ${yn(m.has_urls,'URLs','URLs')}<br>
        ${yn(m.has_numbers,'Numbers/Data','Numbers/Data')}<br>
        ${yn(m.has_quotes,'Quotes','Quotes')}
      </div>
      <div><strong>Language Patterns:</strong><br>
        ${yn(m.has_hedging,'Hedging language','Hedging language')}<br>
        ${yn(m.has_absolutes,'Absolute claims','Absolute claims')}<br>
        ${yn(m.has_technical,'Technical terms','Technical terms')}
      </div>
    </div>`;
}

// ── G. Download/Export ──
function downloadFile(name, content, mime) {
  const blob = new Blob([content], {type: mime});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name; a.click();
  URL.revokeObjectURL(a.href);
}

document.getElementById('dl-txt').addEventListener('click', () => {
  if (!lastReport) return;
  const r = lastReport;
  let lines = ['='.repeat(60),'AI TRUST DASHBOARD — ANALYSIS REPORT','='.repeat(60),'',
    'Trust Score: '+Math.round(r.composite_score*100)+'% ('+r.trust_label+')',r.trust_description,'',
    'Tools Run: '+r.tools_succeeded+'/'+r.tools_run,'Issues Found: '+r.issues_found,
    'Processing Time: '+Math.round(r.total_processing_ms)+'ms','','-'.repeat(60),'TOOL RESULTS','-'.repeat(60)];
  for (const t of Object.values(r.tool_results)) {
    lines.push('','  '+t.label,'  Score: '+Math.round(t.score*100)+'% — '+t.interpretation[0],'  '+t.interpretation[1]);
  }
  if (r.recommendations.length) {
    lines.push('','-'.repeat(60),'RECOMMENDATIONS','-'.repeat(60));
    r.recommendations.forEach(rec => lines.push('  - '+rec));
  }
  lines.push('','='.repeat(60),'Generated by AI Trust Dashboard','='.repeat(60));
  downloadFile('trust_report.txt', lines.join('\\n'), 'text/plain');
});

document.getElementById('dl-html').addEventListener('click', () => {
  if (!lastReport) return;
  const r = lastReport;
  let rows = '';
  for (const t of Object.values(r.tool_results)) {
    const c = sevColor(t.score);
    rows += '<tr><td>'+t.label+'</td><td style="color:'+c+';font-weight:bold">'+Math.round(t.score*100)+'%</td><td>'+t.interpretation[0]+'</td></tr>';
  }
  const html = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>AI Trust Report</title>'+
    '<style>body{font-family:system-ui;max-width:800px;margin:2rem auto;padding:0 1rem;line-height:1.6}'+
    'h1{color:#333}table{width:100%;border-collapse:collapse}td,th{padding:8px 12px;border-bottom:1px solid #eee;text-align:left}'+
    '.score{font-size:2rem;font-weight:bold;color:'+r.trust_color+'}</style></head>'+
    '<body><h1>AI Trust Analysis Report</h1>'+
    '<p class="score">'+Math.round(r.composite_score*100)+'% — '+r.trust_label+'</p>'+
    '<p>'+r.trust_description+'</p>'+
    '<table><tr><th>Tool</th><th>Score</th><th>Assessment</th></tr>'+rows+'</table>'+
    '<p style="color:#888;margin-top:2rem">Generated by AI Trust Dashboard</p></body></html>';
  downloadFile('trust_report.html', html, 'text/html');
});

// ── H. Keyboard nav for tabs ──
document.getElementById('cat-tabs')?.addEventListener('keydown', e => {
  const tabs = [...e.currentTarget.querySelectorAll('[role="tab"]')];
  const idx = tabs.indexOf(e.target);
  if (idx < 0) return;
  let next = -1;
  if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = (idx+1) % tabs.length;
  else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') next = (idx-1+tabs.length) % tabs.length;
  else if (e.key === 'Home') next = 0;
  else if (e.key === 'End') next = tabs.length - 1;
  if (next >= 0) { e.preventDefault(); tabs[next].click(); tabs[next].focus(); }
});

// ── Init ──
initPyodide();
"""


# ═══════════════════════════════════════════════════════════════════
# 5. Main Build
# ═══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Build static site for GitHub Pages")
    parser.add_argument("--output", default="docs", help="Output directory (default: docs)")
    args = parser.parse_args()

    project_root = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(project_root, args.output)

    print(f"Building static site to {out_dir}/")
    print()

    # Create output dir (overwrite files in-place if dir locked)
    os.makedirs(out_dir, exist_ok=True)

    # 1. Bundle Python packages
    print("[1/4] Bundling Python packages...")
    bundle_packages(project_root, os.path.join(out_dir, "python_packages.zip"))

    # 2. Generate CSS
    print("[2/4] Generating CSS (WCAG 2.2 AAA)...")
    css = generate_css()
    css_path = os.path.join(out_dir, "style.css")
    with open(css_path, "w", encoding="utf-8") as f:
        f.write(css)
    print(f"  style.css: {len(css) / 1024:.0f} KB")

    # 3. Generate HTML
    print("[3/4] Generating HTML...")
    html = generate_html()
    html_path = os.path.join(out_dir, "index.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  index.html: {len(html) / 1024:.0f} KB")

    # 4. Generate JavaScript
    print("[4/4] Generating JavaScript (Pyodide + Plotly.js)...")
    js = generate_js()
    js_path = os.path.join(out_dir, "app.js")
    with open(js_path, "w", encoding="utf-8") as f:
        f.write(js)
    print(f"  app.js: {len(js) / 1024:.0f} KB")

    print()
    print("Build complete!")
    print()
    print("To test locally:")
    print(f"  cd {args.output} && python -m http.server 8000")
    print("  Open http://localhost:8000")
    print()
    print("To deploy to GitHub Pages:")
    print("  1. git add docs/ && git commit -m 'Add static site'")
    print("  2. git push")
    print("  3. GitHub repo > Settings > Pages > Source: 'Deploy from branch'")
    print("     Branch: main, Folder: /docs")
    print()


if __name__ == "__main__":
    main()
