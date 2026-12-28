# AI Trust Dashboard

A multi-dimensional trust analysis system for AI-generated text. Paste any AI output and instantly evaluate it across **9 trust dimensions** with visual scoring, actionable recommendations, and exportable reports.

**Live Demo:** [wolfwdavid.github.io/vibe_forward](https://wolfwdavid.github.io/vibe_forward/)

GitHub: [wolfwdavid](https://github.com/wolfwdavid)

Built for the **vibeFORWARD Hackathon** — Track 1: Trust & Transparency.

---

## What It Does

The AI Trust Dashboard answers one question: **"Can I trust this AI output?"**

It scores text across 9 dimensions using heuristic, keyword- and regex-based text features. The 9 tool packages share one generic template (same pipeline code, different names and labels); the per-dimension scores come from weighted feature counts in `trust_engine/engine.py`:

| Dimension | What It Is Meant to Indicate |
|-----------|---------------|
| **Hallucination Detection** | Factual claims not grounded in evidence |
| **Source Grounding** | Whether outputs are anchored to known sources |
| **Transparency Report** | Model behavior, capabilities, and limitations documentation |
| **Explainability Documentation** | Human-readable explanations of model decisions |
| **Right to Explanation** | Individual-level explanations for decisions affecting users |
| **Interpretability Analysis** | Internal model reasoning and decision circuits |
| **Content Provenance** | Origin and authenticity tracking of AI content |
| **Model Lineage** | Traceability from training data to deployment |
| **Model Audit** | Pre-deployment safety, fairness, and compliance |

These scores are surface-level proxies (citation, URL, number, hedging and absolute-word densities). The code does not verify facts, check claims against sources, or inspect any model, so there is no actual hallucination-detection or grounding logic.

Each dimension produces a **0-100% score** with a human-readable verdict (e.g., "Minimal hallucination risk" or "Poorly grounded"). Scores are weighted into a **composite trust score** with an overall trust level: HIGH, MODERATE, LOW, or VERY LOW.

---

## Architecture

```
                    User Input (AI-generated text)
                              |
                              v
                    +-------------------+
                    |   TrustEngine     |  Orchestrator
                    |   (engine.py)     |  Extracts text features,
                    +-------------------+  routes to all 9 tools
                     /    |    |    \
                    v     v    v     v
            +--------+ +--------+ +--------+    9 analysis tools
            | Halluc | | Ground | | Transp |    (pure Python, stdlib)
            | Detect | | Engine | | Report |    Each: engine + analyzer
            +--------+ +--------+ +--------+    + validator + reporter
                    \     |    /
                     v    v   v
                    +-------------------+
                    | Score Interpreter  |  Maps 0-1 scores to
                    | (score_interpreter)|  human-readable verdicts
                    +-------------------+
                              |
                              v
                    +-------------------+
                    |   TrustReport     |  Composite score, per-tool
                    |   (dataclass)     |  results, recommendations
                    +-------------------+
                              |
                    +---------+---------+
                    |                   |
                    v                   v
            +-------------+    +----------------+
            |  Streamlit  |    |  Static Site   |
            |  (app.py)   |    |  (docs/)       |
            |  Server-    |    |  Pyodide WASM  |
            |  based UI   |    |  Client-side   |
            +-------------+    +----------------+
```

### Scoring Formula

Each tool's own template score is `0.6 * completeness + 0.4 * complexity`:

- **Completeness**: fraction of non-null data fields (richer text = more fields populated)
- **Complexity**: `min(len(str(data)) / 1000, 1.0)` (longer, more detailed text scores higher)

`TrustEngine` overrides that generic score with a per-dimension weighted sum of the text features below (`_score_tool` in `trust_engine/engine.py`) — for example, the hallucination score rewards citation, hedging, date and number density and penalizes absolute words.

The **composite trust score** is a weighted average across all 9 tools:
- Verification (hallucination + grounding): 35%
- Transparency (transparency + explainability + right-to-explain): 30%
- Interpretability: 15%
- Provenance & lineage: 12%
- Audit: 8%

### Text Feature Extraction

Before scoring, the engine extracts analytical features from the input:
- Citation detection (e.g., `Smith et al. (2024)`, `[1]`)
- URL presence
- Numeric data points
- Hedging language ("might", "approximately", "possibly")
- Absolute claims ("always", "never", "definitely")
- Technical terminology
- Lexical diversity (unique words / total words)

These features are weighted differently per dimension, producing differentiated scores across dimensions.

---

## Two Deployment Modes

### 1. Streamlit App (Server-based)

```bash
pip install -r requirements.txt
streamlit run app.py
```

Full-featured dashboard with Plotly charts, interactive sidebar, progress animations, and downloadable reports.

### 2. Static Site on GitHub Pages (Serverless)

```bash
python build_static.py
# Generates docs/ folder — deploy to any static host
```

Runs the **entire Python analysis engine in the browser** via [Pyodide](https://pyodide.org) (Python compiled to WebAssembly). No backend server needed.

**How it works:**
1. Browser loads Pyodide (~10MB, cached after first visit)
2. Fetches `python_packages.zip` (140KB) containing all analysis tools
3. Extracts into Pyodide's virtual filesystem
4. On "Analyze" click: runs `TrustEngine.analyze()` client-side via WebAssembly
5. Results rendered with Plotly.js charts

---

## Project Structure

```
vibe_forward/
  app.py                    # Streamlit entry point
  build_static.py           # Static site generator (Pyodide + Plotly.js)
  requirements.txt          # streamlit, plotly, numpy

  trust_engine/             # Core analysis orchestrator
    engine.py               # TrustEngine class, TrustReport dataclass
    tool_registry.py        # Tool metadata, categories, weights
    score_interpreter.py    # Score-to-verdict mapping, recommendations

  tools/                    # 10 analysis & visualization tools
    hallucination_detect/   # Hallucination dimension (template package)
    grounding_engine/       # Source grounding dimension (template package)
    interpretability_engine/# Model interpretability analysis
    transparency_report/    # Transparency documentation
    explainability_doc/     # Explainability documentation
    right_to_explain/       # Right-to-explanation compliance
    provenance_tracker/     # Content provenance tracking
    model_audit/            # Model safety & compliance audit
    model_lineage/          # Training-to-deployment lineage
    dashboard_builder/      # Dashboard visualization (HTML export)

  ui/                       # Streamlit-specific UI components
    components.py           # Plotly chart builders (gauge, radar, bar)
    styles.py               # WCAG 2.2 AAA CSS

  docs/                     # Generated static site (GitHub Pages)
    index.html              # SvelteKit static build entry (`npm run deploy`)
    _app/                   # Built JS/CSS (Pyodide bootstrap + Plotly.js charts + UI)
    python_packages.zip     # Bundled Python packages
    qr-code.png             # QR code linking to live site
```

Each of the 9 analysis tools is the same template with class names and labels changed:
```
tool_name/
  __init__.py     # Package exports
  core.py         # Orchestrator class (run, report, stats)
  models.py       # Data structures (Config, Record, Result, Stats)
  engine.py       # Processing pipeline + scoring
  analyzer.py     # Statistical analysis (trends, outliers, percentiles)
  validator.py    # Configurable validation rules
  config.py       # Settings management
  reporter.py     # Report generation (text, dict, table)
```

---

## Accessibility (WCAG 2.2 Level AAA)

The dashboard meets WCAG 2.2 Level AAA across both Streamlit and static deployments:

| Criterion | Implementation |
|-----------|---------------|
| 1.4.1 Use of Color | Score badges use text labels + borders, never color-alone |
| 1.4.6 Contrast (Enhanced) | All colors pass 7:1 on white, dark-mode variants for #0e1117 |
| 1.4.8 Visual Presentation | max-width 80ch, line-height 1.6, no justified text |
| 1.4.12 Text Spacing | CSS tolerates user overrides |
| 2.3.1 Three Flashes | `prefers-reduced-motion: reduce` disables all animations |
| 2.4.1 Bypass Blocks | Skip-to-main-content link on Tab focus |
| 2.4.7/11/13 Focus | 3px solid blue outline, z-index 9999 (never obscured) |
| ARIA Landmarks | `role="main"`, `role="complementary"`, `role="tablist"` |
| Screen Readers | `.sr-only` status prefixes, aria-labels on all interactive elements |
| Keyboard Nav | Arrow keys for tabs, Enter/Space activation, full keyboard access |

Light and dark themes are both AAA-compliant with a toggle in the sidebar. Theme preference persists via localStorage.

---

## Quick Start

```bash
# Clone
git clone https://github.com/wolfwdavid/vibe_forward.git
cd vibe_forward

# Install dependencies
pip install -r requirements.txt

# Run Streamlit version
streamlit run app.py

# OR build static site for GitHub Pages
python build_static.py
cd docs && python -m http.server 8000
# Open http://localhost:8000
```

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| streamlit | >= 1.30.0 | Web UI framework (server mode only) |
| plotly | >= 5.18.0 | Interactive charts |
| numpy | >= 1.24.0 | Dashboard builder HTML export |

The 9 analysis tools are **pure Python standard library** with zero external dependencies.

---

## License

Built for vibeFORWARD Hackathon 2026 — Track 1: Trust & Transparency.
