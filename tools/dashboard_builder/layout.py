"""
Grid layout engine for AI Dashboard Builder.

The :class:`LayoutEngine` implements a 12-column grid system inspired by
CSS Grid / Bootstrap.  Widgets and charts are placed at ``(row, col)``
positions with ``(width, height)`` spans.  Includes collision detection,
auto-layout (vertical stacking), responsive breakpoint simulation,
gap/padding configuration, and layout serialisation.
"""

import uuid
import time
from typing import Optional, List, Dict, Any, Tuple, Set


class _Placement:
    """Internal record for a single item placed on the grid."""

    __slots__ = ("item_id", "item_type", "row", "col", "width", "height")

    def __init__(
        self,
        item_id: str,
        item_type: str,
        row: int,
        col: int,
        width: int,
        height: int,
    ) -> None:
        self.item_id = item_id
        self.item_type = item_type
        self.row = row
        self.col = col
        self.width = width
        self.height = height

    def cells(self) -> Set[Tuple[int, int]]:
        """Return all (row, col) cells occupied by this placement."""
        return {
            (self.row + dr, self.col + dc)
            for dr in range(self.height)
            for dc in range(self.width)
        }

    def to_dict(self) -> Dict[str, Any]:
        return {
            "item_id": self.item_id,
            "item_type": self.item_type,
            "row": self.row,
            "col": self.col,
            "width": self.width,
            "height": self.height,
        }


class LayoutEngine:
    """12-column grid layout for dashboard components.

    Items are placed explicitly via :meth:`place` or automatically via
    :meth:`auto_place`.  The engine detects collisions and provides
    helpers for responsive breakpoint simulation and ASCII rendering.

    Example::

        le = LayoutEngine()
        le.place("chart_abc", "chart", row=0, col=0, width=6, height=4)
        le.place("kpi_xyz",   "widget", row=0, col=6, width=6, height=2)
        print(le.render_grid())
    """

    COLUMNS: int = 12
    BREAKPOINTS: Dict[str, int] = {
        "xl": 12,
        "lg": 12,
        "md": 8,
        "sm": 6,
        "xs": 4,
    }

    def __init__(
        self,
        gap: int = 1,
        padding: int = 1,
        max_rows: int = 100,
    ) -> None:
        self.id: str = uuid.uuid4().hex[:12]
        self.created_at: float = time.time()
        self._placements: Dict[str, _Placement] = {}
        self._order: List[str] = []
        self.gap: int = gap
        self.padding: int = padding
        self.max_rows: int = max_rows
        self._auto_cursor_row: int = 0

    # ------------------------------------------------------------------
    # Placement
    # ------------------------------------------------------------------

    def place(
        self,
        item_id: str,
        item_type: str = "widget",
        row: int = 0,
        col: int = 0,
        width: int = 6,
        height: int = 2,
    ) -> Dict[str, Any]:
        """Place an item on the grid at a specific position.

        Args:
            item_id: Unique identifier for the component.
            item_type: ``"chart"`` or ``"widget"``.
            row: Starting row (0-indexed).
            col: Starting column (0-indexed, max 11).
            width: Column span (1-12).
            height: Row span (>= 1).

        Returns:
            Placement summary dict.

        Raises:
            ValueError: On out-of-bounds or collision.
        """
        width = max(1, min(width, self.COLUMNS))
        if col < 0 or col + width > self.COLUMNS:
            raise ValueError(
                f"Placement col={col}, width={width} exceeds "
                f"{self.COLUMNS}-column grid"
            )
        if row < 0:
            raise ValueError("Row must be >= 0")

        p = _Placement(item_id, item_type, row, col, width, height)

        # Collision detection (exclude self if re-placing)
        new_cells = p.cells()
        for pid, existing in self._placements.items():
            if pid == item_id:
                continue
            if new_cells & existing.cells():
                raise ValueError(
                    f"Collision: '{item_id}' overlaps with '{pid}' "
                    f"at cells {new_cells & existing.cells()}"
                )

        self._placements[item_id] = p
        if item_id not in self._order:
            self._order.append(item_id)
        return p.to_dict()

    def auto_place(
        self,
        item_id: str,
        item_type: str = "widget",
        width: int = 12,
        height: int = 2,
    ) -> Dict[str, Any]:
        """Automatically place an item by stacking vertically.

        Finds the next available row that fits *width* x *height* without
        collision, starting from the auto-cursor position.
        """
        width = max(1, min(width, self.COLUMNS))
        col = 0
        row = self._auto_cursor_row

        # Try to fit on the current row first
        for attempt_row in range(row, row + self.max_rows):
            for attempt_col in range(0, self.COLUMNS - width + 1):
                candidate = _Placement(
                    item_id, item_type, attempt_row, attempt_col, width, height
                )
                conflict = False
                for existing in self._placements.values():
                    if candidate.cells() & existing.cells():
                        conflict = True
                        break
                if not conflict:
                    self._placements[item_id] = candidate
                    if item_id not in self._order:
                        self._order.append(item_id)
                    self._auto_cursor_row = attempt_row + height
                    return candidate.to_dict()

        # Fallback: place at far bottom
        far_row = self._get_max_row() + 1
        p = _Placement(item_id, item_type, far_row, 0, width, height)
        self._placements[item_id] = p
        if item_id not in self._order:
            self._order.append(item_id)
        self._auto_cursor_row = far_row + height
        return p.to_dict()

    def move(
        self, item_id: str, row: int, col: int
    ) -> Dict[str, Any]:
        """Move an existing item to a new (row, col) keeping its size."""
        p = self._get(item_id)
        old_p = _Placement(
            p.item_id, p.item_type, p.row, p.col, p.width, p.height
        )
        # Temporarily remove to avoid self-collision
        del self._placements[item_id]
        try:
            return self.place(item_id, p.item_type, row, col, p.width, p.height)
        except ValueError:
            # Restore original placement on failure
            self._placements[item_id] = old_p
            raise

    def resize(
        self, item_id: str, width: int, height: int
    ) -> Dict[str, Any]:
        """Resize an existing item keeping its position."""
        p = self._get(item_id)
        old_p = _Placement(
            p.item_id, p.item_type, p.row, p.col, p.width, p.height
        )
        del self._placements[item_id]
        try:
            return self.place(item_id, p.item_type, p.row, p.col, width, height)
        except ValueError:
            self._placements[item_id] = old_p
            raise

    def remove(self, item_id: str) -> None:
        """Remove an item from the grid."""
        if item_id in self._placements:
            del self._placements[item_id]
        if item_id in self._order:
            self._order.remove(item_id)

    # ------------------------------------------------------------------
    # Responsive breakpoints
    # ------------------------------------------------------------------

    def simulate_breakpoint(self, breakpoint: str = "md") -> List[Dict[str, Any]]:
        """Return placements adjusted for a responsive breakpoint.

        At smaller breakpoints, items wider than available columns are
        stacked vertically at full width.
        """
        cols = self.BREAKPOINTS.get(breakpoint, self.COLUMNS)
        result: List[Dict[str, Any]] = []
        auto_row = 0
        for pid in self._order:
            p = self._placements.get(pid)
            if not p:
                continue
            w = min(p.width, cols)
            c = min(p.col, cols - w)
            if cols < self.COLUMNS:
                # Stack vertically for smaller screens
                result.append({
                    "item_id": p.item_id,
                    "item_type": p.item_type,
                    "row": auto_row,
                    "col": 0,
                    "width": cols,
                    "height": p.height,
                })
                auto_row += p.height
            else:
                result.append(p.to_dict())
        return result

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def export_layout(self) -> Dict[str, Any]:
        """Export the full layout as a serialisable dict."""
        return {
            "columns": self.COLUMNS,
            "gap": self.gap,
            "padding": self.padding,
            "placements": [self._placements[pid].to_dict() for pid in self._order],
        }

    def import_layout(self, layout: Dict[str, Any]) -> None:
        """Restore a layout from an exported dict."""
        self._placements.clear()
        self._order.clear()
        self._auto_cursor_row = 0
        for p in layout.get("placements", []):
            self.place(
                p["item_id"], p.get("item_type", "widget"),
                p["row"], p["col"], p["width"], p["height"],
            )
        self.gap = layout.get("gap", self.gap)
        self.padding = layout.get("padding", self.padding)

    # ------------------------------------------------------------------
    # ASCII rendering
    # ------------------------------------------------------------------

    def render_grid(self, cell_width: int = 5) -> str:
        """Return a simple ASCII grid showing item placements.

        Each grid cell is *cell_width* chars wide.  Occupied cells show
        the first 3 chars of the item_id; empty cells show ``...``.
        """
        max_row = self._get_max_row() + 1
        if max_row == 0:
            return "(empty grid)"
        max_row = min(max_row, 30)  # cap display

        grid: List[List[str]] = [
            ["." * min(3, cell_width) for _ in range(self.COLUMNS)]
            for _ in range(max_row)
        ]

        for p in self._placements.values():
            label = p.item_id[:3]
            for dr in range(p.height):
                for dc in range(p.width):
                    r, c = p.row + dr, p.col + dc
                    if 0 <= r < max_row and 0 <= c < self.COLUMNS:
                        grid[r][c] = label.ljust(min(3, cell_width))

        lines: List[str] = []
        header = "     " + "".join(
            str(c).center(cell_width) for c in range(self.COLUMNS)
        )
        lines.append(header)
        sep = "     " + "-" * (self.COLUMNS * cell_width)
        lines.append(sep)
        for r_idx, row in enumerate(grid):
            row_str = f" {r_idx:>2} |" + "|".join(
                cell.center(cell_width) for cell in row
            ) + "|"
            lines.append(row_str)
        lines.append(sep)
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Inspection
    # ------------------------------------------------------------------

    def list_placements(self) -> List[Dict[str, Any]]:
        """Return all placements in order."""
        return [self._placements[pid].to_dict() for pid in self._order
                if pid in self._placements]

    def get_stats(self) -> Dict[str, Any]:
        """Return summary statistics about the layout."""
        total_cells = (self._get_max_row() + 1) * self.COLUMNS if self._placements else 0
        used = sum(len(p.cells()) for p in self._placements.values())
        return {
            "id": self.id,
            "columns": self.COLUMNS,
            "placement_count": len(self._placements),
            "max_row": self._get_max_row(),
            "total_cells": total_cells,
            "used_cells": used,
            "utilisation": round(used / total_cells, 2) if total_cells else 0.0,
            "gap": self.gap,
            "padding": self.padding,
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get(self, item_id: str) -> _Placement:
        if item_id not in self._placements:
            raise KeyError(f"Item '{item_id}' not in layout")
        return self._placements[item_id]

    def _get_max_row(self) -> int:
        if not self._placements:
            return 0
        return max(p.row + p.height - 1 for p in self._placements.values())
