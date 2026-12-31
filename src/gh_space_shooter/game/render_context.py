"""Rendering context for drawable objects."""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class RenderContext:
    """
    Context providing rendering helpers and constants to drawable objects.

    This encapsulates all the information needed to render game objects,
    including colors, sizes, and helper functions. Can be extended for theming.
    """

    # Size constants
    cell_size: int
    cell_spacing: int
    padding: int
    ship_size: int

    # Colors - can be customized for different themes
    background_color: Tuple[int, int, int]
    grid_color: Tuple[int, int, int]
    ship_color: Tuple[int, int, int]
    bullet_color: Tuple[int, int, int]
    enemy_colors: dict[int, Tuple[int, int, int]]  # Maps health level to color

    def get_cell_position(self, x: float, y: float) -> tuple[float, float]:
        """
        Get the pixel position (x, y) for a grid coordinate.

        Args:
            x: Week position (0-52, can be fractional for smooth animation)
            y: Day position (0-6, can be fractional for smooth animation)

        Returns:
            Tuple of (x, y) pixel coordinates
        """
        return (
            self.padding + x * (self.cell_size + self.cell_spacing),
            self.padding + y * (self.cell_size + self.cell_spacing),
        )

    @staticmethod
    def darkmode() -> "RenderContext":
        """Predefined dark mode rendering context."""
        return RenderContext(
            # The size and gaps of the days in GitHub's contribution graph
            cell_size=10,
            cell_spacing=3,
            padding=40,
            ship_size=12,
            background_color=(13, 17, 23),
            grid_color=(22, 27, 34),
            # GitHub's dark theme
            enemy_colors={1: (3, 58, 22), 2: (25, 108, 46), 3: (46, 160, 67), 4: (86, 211, 100)},
            ship_color=(68, 147, 248),
            bullet_color=(255, 223, 0),
        )
