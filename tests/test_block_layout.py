"""Blocks follow GitHub's contribution graph: 10px squares with 3px gaps."""

import pytest

from gh_space_shooter.game import Animator, ColumnStrategy
from gh_space_shooter.game.game_state import GameState
from gh_space_shooter.game.render_context import RenderContext
from gh_space_shooter.game.renderer import Renderer
from gh_space_shooter.output import SvgOutputProvider

from smil import SVG, numbers, parse

SIZE, STEP = 10, 13


def _animator() -> Animator:
    """Two weeks in which every day has the same level."""
    day = {"level": 4, "date": "", "count": 1}
    weeks = [{"days": [dict(day) for _ in range(7)]} for _ in range(2)]
    data = {"username": "test", "total_contributions": 14, "weeks": weeks}
    return Animator(data, ColumnStrategy(), fps=25)


def test_picture_is_as_wide_as_the_graph():
    image = next(_animator().generate_frames(max_frames=1))
    assert image.size == (2 * 40 + 52 * STEP, 2 * 40 + 10 * STEP)


@pytest.mark.parametrize("horizontal", [True, False])
def test_raster_blocks_have_the_size_and_gaps_of_the_real_graph(horizontal):
    context = RenderContext.darkmode()
    state = GameState(_animator().contribution_data)
    state.starfield.stars.clear()  # They would show in the gaps.
    image = Renderer(state, context).render_frame()
    middle = context.padding + SIZE // 2
    line = [
        image.getpixel((context.padding + i, middle) if horizontal else (middle, context.padding + i))
        for i in range(-1, 2 * STEP)
    ]
    block, gap = [context.enemy_colors[4]], [context.background_color]
    assert line == gap + 2 * (block * SIZE + gap * (STEP - SIZE))


def test_svg_blocks_have_the_size_and_gaps_of_the_real_graph():
    markup = SvgOutputProvider().encode(_animator_frames(), 80)
    blocks = _svg_blocks(markup)
    corners = {tuple(numbers(path.get("d"))[:2]) for path in blocks}
    # Outlines start one pixel in, after the missing corner.
    assert corners == {(41 + x * STEP, 40 + y * STEP) for x in range(2) for y in range(7)}
    inner = SIZE - 2
    outline = f"h{inner}v1h1v{inner}h-1v1h-{inner}v-1h-1v-{inner}h1z"
    assert all(path.get("d").endswith(outline) for path in blocks)


def test_svg_blocks_stay_equal_when_scaled():
    """Snapping edges to pixels makes scaled blocks differ in size."""
    root = parse(SvgOutputProvider().encode(_animator_frames(), 80))
    group = _block_group(root)
    assert group.get("shape-rendering") == "auto"


def _animator_frames():
    return SvgOutputProvider().frame_stream(_animator(), 1)


def _block_group(root):
    fill = "#57f287"
    return next(g for g in root.find(f"{SVG}g").findall(f"{SVG}g") if g.get("fill") == fill)


def _svg_blocks(markup):
    return _block_group(parse(markup)).findall(f"{SVG}path")
