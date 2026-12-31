"""Enemy objects representing contribution graph data."""

from typing import TYPE_CHECKING

from PIL import ImageDraw

from .drawable import Drawable
from .explosion import Explosion

if TYPE_CHECKING:
    from ..game_state import GameState
    from ..render_context import RenderContext

# How much of the corner pixel, and of the two next to it, a rounded corner covers
_CORNER_ALPHA = 86
_NEAR_CORNER_ALPHA = 216


class Enemy(Drawable):
    """Represents an enemy at a specific position."""

    def __init__(self, x: int, y: int, health: int, game_state: "GameState"):
        """
        Initialize an enemy.

        Args:
            x: Week position in contribution grid (0-52)
            y: Day position in contribution grid (0-6, Sun-Sat)
            health: Initial health/lives (1-4)
            game_state: Reference to game state for self-removal when destroyed
        """
        self.enemy_id = f"{x}:{y}"
        self.x = x
        self.y = y
        self.health = health
        self.game_state = game_state

    def take_damage(self) -> None:
        """
        Enemy takes 1 damage and removes itself from game if destroyed.
        Creates a large explosion when destroyed.
        """
        self.health -= 1
        if self.health <= 0:
            # Create large explosion with green color (enemy color)
            explosion = Explosion(self.x, self.y, "large", self.game_state)
            self.game_state.explosions.append(explosion)
            self.game_state.enemies.remove(self)

    def animate(self, delta_time: float) -> None:
        """Update enemy state for next frame (enemies don't animate currently)."""
        pass

    def draw(self, draw: ImageDraw.ImageDraw, context: "RenderContext") -> None:
        """Draw the enemy at its position with rounded corners."""
        x, y = context.get_cell_position(self.x, self.y)
        color = context.enemy_colors.get(self.health, context.enemy_colors[1])

        # Pillow includes the right and bottom edges.
        right, bottom = x + context.cell_size - 1, y + context.cell_size - 1
        draw.rectangle([x, y, right, bottom], fill=color)
        # Pillow does not smooth corners. Fade the pixels that a corner with a
        # radius of 2 covers partly, as browsers do.
        corners = [(x, y, 1, 1), (right, y, -1, 1), (x, bottom, 1, -1), (right, bottom, -1, -1)]
        draw.point([(cx, cy) for cx, cy, _, _ in corners], fill=(*color, _CORNER_ALPHA))
        draw.point(
            [p for cx, cy, dx, dy in corners for p in ((cx + dx, cy), (cx, cy + dy))],
            fill=(*color, _NEAR_CORNER_ALPHA),
        )
