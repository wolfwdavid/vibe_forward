# Built With

## Languages
- **Python** - analysis engine, all 9 tools
- **JavaScript** - frontend logic, Pyodide bridge
- **HTML5** - semantic markup
- **CSS3** - theming, WCAG AAA styling

## Frameworks & Libraries
- **SvelteKit** - reactive component framework
- **Svelte 5** - UI components with stores
- **Vite** - build tooling
- **@sveltejs/adapter-static** - static site generation
- **Plotly.js** - interactive gauge, radar, and bar charts
- **Pyodide** - Python runtime in the browser (WebAssembly)
- **pypdf** - PDF text extraction
- **Streamlit** - original prototype frontend (alternative deployment)

## Platforms & Hosting
- **GitHub Pages** - static site hosting
- **GitHub** - version control and CI/CD
- **WebAssembly** - browser-based Python execution

## Python Standard Library
- `re`, `hashlib`, `zlib` - text processing, hashing, decompression
- `dataclasses`, `typing` - structured data models
- `json` - Python-to-JavaScript serialization bridge
- `collections`, `math`, `uuid`, `time` - core utilities

## Developer Tools
- **Node.js 22** - build environment
- **npm** - package management
- **Git** - version control
- **GitHub CLI (`gh`)** - Pages configuration

## Design & Accessibility
- **WCAG 2.2 Level AAA** - accessibility compliance standard
- **ARIA landmarks & roles** - screen reader support
- **CSS custom properties** - theming system
- **`prefers-color-scheme`** - system theme detection
- **`prefers-reduced-motion`** - motion sensitivity support

## Internationalization (10 languages)
- English, Spanish, Chinese (Simplified), Tagalog, Vietnamese, Arabic (RTL), French, Korean, Russian, German
- Custom key-based i18n system with localStorage persistence

## Data Formats
- **TXT, MD, HTML, PDF** - supported input file formats
- **ZIP** - Python package bundling for Pyodide virtual filesystem
- **JSON** - analysis result serialization

## What we deliberately did NOT use
- **No backend server** - entirely client-side via WebAssembly
- **No database** - stateless analysis, no data persistence
- **No external APIs** - no OpenAI, Anthropic, or Google API calls
- **No authentication** - zero user data collected
- **No tracking** - complete privacy by design
