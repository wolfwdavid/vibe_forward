"""
Theme manager for AI Dashboard Builder.

The :class:`ThemeManager` defines visual themes that control how every
component in a dashboard is rendered.  Each theme specifies background,
text, accent colours, chart colour palettes (8 colours), border style,
and font-weight simulation.  Themes can be applied globally and queried
per-component for consistent visual output.
"""

import uuid
import time
from typing import Optional, List, Dict, Any, Tuple


# -----------------------------------------------------------------------
# Theme definitions
# -----------------------------------------------------------------------

_THEMES: Dict[str, Dict[str, Any]] = {
    "light": {
        "name": "Light",
        "background": "#ffffff",
        "text": "#1a1a2e",
        "accent": "#3498db",
        "secondary": "#ecf0f1",
        "success": "#27ae60",
        "warning": "#f39c12",
        "danger": "#e74c3c",
        "border_style": "thin",
        "border_char": "-",
        "corner_char": "+",
        "vert_char": "|",
        "font_weight": "normal",
        "chart_palette": [
            "#3498db", "#e74c3c", "#2ecc71", "#f39c12",
            "#9b59b6", "#1abc9c", "#e67e22", "#34495e",
        ],
        "bar_filled": "#",
        "bar_empty": ".",
        "sparkline_chars": "_.-~^",
    },
    "dark": {
        "name": "Dark",
        "background": "#1a1a2e",
        "text": "#e0e0e0",
        "accent": "#00d4ff",
        "secondary": "#16213e",
        "success": "#00ff88",
        "warning": "#ffaa00",
        "danger": "#ff4444",
        "border_style": "heavy",
        "border_char": "=",
        "corner_char": "#",
        "vert_char": "||",
        "font_weight": "bold",
        "chart_palette": [
            "#00d4ff", "#ff4444", "#00ff88", "#ffaa00",
            "#bb77ff", "#44ffcc", "#ff8844", "#88aaff",
        ],
        "bar_filled": "@",
        "bar_empty": " ",
        "sparkline_chars": "_.-~*",
    },
    "corporate": {
        "name": "Corporate",
        "background": "#f5f5f5",
        "text": "#333333",
        "accent": "#003366",
        "secondary": "#e8edf2",
        "success": "#006644",
        "warning": "#cc8400",
        "danger": "#cc0000",
        "border_style": "double",
        "border_char": "=",
        "corner_char": "+",
        "vert_char": "||",
        "font_weight": "bold",
        "chart_palette": [
            "#003366", "#006644", "#cc8400", "#660033",
            "#336699", "#669933", "#996633", "#333333",
        ],
        "bar_filled": "#",
        "bar_empty": "-",
        "sparkline_chars": "_.-~^",
    },
    "vibrant": {
        "name": "Vibrant",
        "background": "#0d0d0d",
        "text": "#ffffff",
        "accent": "#ff006e",
        "secondary": "#1a1a2e",
        "success": "#00f5d4",
        "warning": "#fee440",
        "danger": "#ff006e",
        "border_style": "fancy",
        "border_char": "*",
        "corner_char": "*",
        "vert_char": "*",
        "font_weight": "extra-bold",
        "chart_palette": [
            "#ff006e", "#00f5d4", "#fee440", "#8338ec",
            "#3a86ff", "#fb5607", "#ffbe0b", "#ff5400",
        ],
        "bar_filled": "*",
        "bar_empty": ".",
        "sparkline_chars": ".oO@#",
    },
    "monochrome": {
        "name": "Monochrome",
        "background": "#ffffff",
        "text": "#000000",
        "accent": "#555555",
        "secondary": "#e0e0e0",
        "success": "#333333",
        "warning": "#777777",
        "danger": "#000000",
        "border_style": "thin",
        "border_char": "-",
        "corner_char": "+",
        "vert_char": "|",
        "font_weight": "normal",
        "chart_palette": [
            "#000000", "#333333", "#555555", "#777777",
            "#999999", "#bbbbbb", "#dddddd", "#444444",
        ],
        "bar_filled": "#",
        "bar_empty": " ",
        "sparkline_chars": " .:oO",
    },
}


class ThemeManager:
    """Manage and apply visual themes to dashboard components.

    Maintains the active theme name, provides look-up helpers for individual
    style attributes, and supports custom theme registration.

    Example::

        tm = ThemeManager()
        tm.set_theme("dark")
        palette = tm.get_chart_palette()
    """

    AVAILABLE_THEMES: List[str] = list(_THEMES.keys())

    def __init__(self) -> None:
        self.id: str = uuid.uuid4().hex[:12]
        self.created_at: float = time.time()
        self._active_theme: str = "light"
        self._custom_themes: Dict[str, Dict[str, Any]] = {}
        self._overrides: Dict[str, Any] = {}

    # ------------------------------------------------------------------
    # Theme selection
    # ------------------------------------------------------------------

    def set_theme(self, name: str) -> Dict[str, Any]:
        """Activate a built-in or custom theme by *name*.

        Returns:
            A summary dict with *theme* name and key properties.

        Raises:
            ValueError: If the theme name is not recognised.
        """
        all_themes = {**_THEMES, **self._custom_themes}
        if name not in all_themes:
            available = ", ".join(sorted(all_themes.keys()))
            raise ValueError(
                f"Unknown theme '{name}'. Available: {available}"
            )
        self._active_theme = name
        self._overrides = {}
        return {
            "theme": name,
            "display_name": all_themes[name]["name"],
            "background": all_themes[name]["background"],
            "accent": all_themes[name]["accent"],
        }

    def get_active_theme(self) -> str:
        """Return the name of the currently active theme."""
        return self._active_theme

    # ------------------------------------------------------------------
    # Attribute helpers
    # ------------------------------------------------------------------

    def _resolve(self) -> Dict[str, Any]:
        """Return the full definition of the active theme with overrides."""
        all_themes = {**_THEMES, **self._custom_themes}
        base = dict(all_themes.get(self._active_theme, _THEMES["light"]))
        base.update(self._overrides)
        return base

    def get(self, key: str, default: Any = None) -> Any:
        """Return a single theme attribute by *key*."""
        return self._resolve().get(key, default)

    def get_chart_palette(self) -> List[str]:
        """Return the 8-colour chart palette of the active theme."""
        return list(self._resolve()["chart_palette"])

    def get_border_chars(self) -> Tuple[str, str, str]:
        """Return ``(horizontal, vertical, corner)`` border characters."""
        t = self._resolve()
        return t["border_char"], t["vert_char"], t["corner_char"]

    def get_bar_chars(self) -> Tuple[str, str]:
        """Return ``(filled, empty)`` characters for progress/gauge bars."""
        t = self._resolve()
        return t["bar_filled"], t["bar_empty"]

    def get_sparkline_chars(self) -> str:
        """Return the 5-character sparkline intensity string."""
        return self._resolve()["sparkline_chars"]

    # ------------------------------------------------------------------
    # Overrides & custom themes
    # ------------------------------------------------------------------

    def override(self, **kwargs: Any) -> None:
        """Apply per-attribute overrides on top of the active theme."""
        self._overrides.update(kwargs)

    def register_theme(self, name: str, definition: Dict[str, Any]) -> None:
        """Register a fully custom theme.

        The *definition* must contain at least the keys present in the
        built-in themes.  Missing keys are filled from the *light* default.
        """
        base = dict(_THEMES["light"])
        base.update(definition)
        base.setdefault("name", name.title())
        self._custom_themes[name] = base

    # ------------------------------------------------------------------
    # Inspection
    # ------------------------------------------------------------------

    def list_themes(self) -> List[Dict[str, str]]:
        """Return a list of ``{"name", "display_name"}`` dicts."""
        all_themes = {**_THEMES, **self._custom_themes}
        return [
            {"name": k, "display_name": v["name"]}
            for k, v in sorted(all_themes.items())
        ]

    def get_full_theme(self) -> Dict[str, Any]:
        """Return the complete resolved theme dictionary."""
        return self._resolve()

    def get_stats(self) -> Dict[str, Any]:
        """Return summary statistics about theme configuration."""
        return {
            "id": self.id,
            "active_theme": self._active_theme,
            "builtin_count": len(_THEMES),
            "custom_count": len(self._custom_themes),
            "override_count": len(self._overrides),
        }
