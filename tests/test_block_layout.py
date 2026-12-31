"""Blocks look like the days in the dark theme of GitHub's contribution graph."""

import pytest

from gh_space_shooter.game import Animator, ColumnStrategy
from gh_space_shooter.game.game_state import GameState
from gh_space_shooter.game.render_context import RenderContext
from gh_space_shooter.game.renderer import Renderer
from gh_space_shooter.output import SvgOutputProvider
from gh_space_shooter.output._svg_shared import _tl_hex

from smil import SVG, numbers, parse

SIZE, STEP = 10, 13
COLORS = {1: "#033a16", 2: "#196c2e", 3: "#2ea043", 4: "#56d364"}


def _animator() -> Animator:
    """Two weeks in which every day has the same level."""
    day = {"level": 4, "date": "", "count": 1}
    weeks = [{"days": [dict(day) for _ in range(7)]} for _ in range(2)]
    data = {"username": "test", "total_contributions": 14, "weeks": weeks}
    return Animator(data, ColumnStrategy(), fps=25)


def test_picture_is_as_wide_as_the_graph():
    image = next(_animator().generate_frames(max_frames=1))
    assert image.size == (2 * 40 + 53 * STEP, 2 * 40 + 10 * STEP)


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


def test_blocks_have_the_colors_of_the_real_graph():
    colors = RenderContext.darkmode().enemy_colors
    assert {level: _tl_hex(color) for level, color in colors.items()} == COLORS


def test_raster_blocks_have_the_rounded_corners_of_the_real_graph():
    """Compare with the pixels of a day in a screenshot of the real graph."""
    context = RenderContext.darkmode()
    state = GameState(_animator().contribution_data)
    state.starfield.stars.clear()
    image = Renderer(state, context).render_frame()
    ground, block = context.background_color[1], context.enemy_colors[4][1]

    def cover(x, y):
        return (image.getpixel((40 + x, 40 + y))[1] - ground) / (block - ground)

    far = SIZE - 1
    for x, y in ((0, 0), (far, 0), (0, far), (far, far)):
        assert cover(x, y) == pytest.approx(0.37, abs=0.07)
        assert cover(abs(x - 1), y) == pytest.approx(0.87, abs=0.07)
        assert cover(x, abs(y - 1)) == pytest.approx(0.87, abs=0.07)
        assert cover(abs(x - 1), abs(y - 1)) == 1


def test_svg_blocks_have_the_size_and_gaps_of_the_real_graph():
    markup = SvgOutputProvider().encode(_animator_frames(), 80)
    blocks = _svg_blocks(markup)
    corners = {tuple(numbers(path.get("d"))[:2]) for path in blocks}
    # Outlines start after the top left corner.
    assert corners == {(42 + x * STEP, 40 + y * STEP) for x in range(2) for y in range(7)}
    outline = "h6a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2h-6a2 2 0 0 1-2-2v-6a2 2 0 0 1 2-2z"
    assert all(path.get("d").endswith(outline) for path in blocks)


def test_svg_blocks_stay_equal_when_scaled():
    """Snapping edges to pixels makes scaled blocks differ in size."""
    root = parse(SvgOutputProvider().encode(_animator_frames(), 80))
    group = _block_group(root)
    assert group.get("shape-rendering") == "auto"


def _animator_frames():
    return SvgOutputProvider().frame_stream(_animator(), 1)


def _block_group(root):
    return next(g for g in root.find(f"{SVG}g").findall(f"{SVG}g") if g.get("fill") == COLORS[4])


def _svg_blocks(markup):
    return _block_group(parse(markup)).findall(f"{SVG}path")


@pytest.mark.parametrize("position, rows", [(0, [4, 5, 6]), (1, [0, 1, 2])])
def test_partial_weeks_keep_their_weekdays(position, rows):
    """The oldest week may start after Sunday, the latest may end before Saturday."""
    empty, full = ({"level": level, "date": "", "count": 0} for level in (0, 1))
    weeks = [{"days": [empty] * 7}]
    weeks.insert(position, {"days": [full] * 3})
    state = GameState({"username": "test", "total_contributions": 3, "weeks": weeks})
    assert [(enemy.x, enemy.y) for enemy in state.enemies] == [(position, row) for row in rows]
