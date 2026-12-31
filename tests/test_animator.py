"""Tests for Animator."""

import random

import pytest

from gh_space_shooter.game import Animator, ColumnStrategy, RandomStrategy, RowStrategy
from gh_space_shooter.game.drawables import Bullet, Explosion
from gh_space_shooter.game.raster_animation import generate_raster_frames
from gh_space_shooter.github_client import ContributionData


# Sample contribution data for testing
SAMPLE_DATA: ContributionData = {
    "username": "testuser",
    "total_contributions": 9,
    "weeks": [
        {
            "days": [
                {"level": 1, "date": "2024-01-01", "count": 1},
                {"level": 0, "date": "2024-01-02", "count": 0},
                {"level": 2, "date": "2024-01-03", "count": 3},
                {"level": 0, "date": "2024-01-04", "count": 0},
                {"level": 0, "date": "2024-01-05", "count": 0},
                {"level": 3, "date": "2024-01-06", "count": 5},
                {"level": 0, "date": "2024-01-07", "count": 0},
            ]
        }
    ],
}


def test_generate_frames_returns_iterator():
    """generate_frames should return an iterator of PIL Images."""
    strategy = ColumnStrategy()
    animator = Animator(SAMPLE_DATA, strategy, fps=30)

    frames = list(animator.generate_frames())

    assert len(frames) > 0
    assert all(hasattr(f, "save") for f in frames)  # PIL Images have save method


def test_generate_raster_frames_returns_iterator():
    """Raster adapter should return an iterator of PIL Images."""
    strategy = ColumnStrategy()
    animator = Animator(SAMPLE_DATA, strategy, fps=30)

    frames = list(generate_raster_frames(animator))

    assert len(frames) > 0
    assert all(hasattr(f, "save") for f in frames)


def test_iter_state_timeline_returns_elapsed_time_sequence():
    """iter_state_timeline should emit mutable state snapshots with elapsed ms."""
    strategy = ColumnStrategy()
    animator = Animator(SAMPLE_DATA, strategy, fps=20)

    timeline = list(animator.iter_state_timeline(max_frames=5))

    assert len(timeline) == 5
    elapsed = [item[1] for item in timeline]
    assert elapsed == [0, 100, 200, 300, 400]


def test_iter_state_timeline_respects_max_frames():
    """iter_state_timeline should stop at the requested max frame count."""
    strategy = ColumnStrategy()
    animator = Animator(SAMPLE_DATA, strategy, fps=30)

    timeline = list(animator.iter_state_timeline(max_frames=3))

    assert len(timeline) == 3


def _busy_graph() -> ContributionData:
    """A graph whose columns keep several bullets and explosions in the air."""
    return {
        "username": "testuser",
        "total_contributions": 1,
        "weeks": [
            {
                "days": [
                    {"level": (week * 3 + day) % 5, "date": "", "count": 0} for day in range(7)
                ]
            }
            for week in range(8)
        ],
    }


def test_removing_one_object_does_not_hold_up_the_next(default_game_state):
    """Bullets and explosions leave their list while it is being animated."""
    state = default_game_state
    state.bullets = [Bullet(x, state) for x in range(3)]
    state.bullets[0].y = -10
    state.explosions = [Explosion(x, 0, "small", state) for x in range(3)]
    state.explosions[0].elapsed_time = state.explosions[0].duration
    bullets, explosions = state.bullets[1:], state.explosions[1:]
    start = bullets[0].y

    state.animate(0.01)

    assert state.bullets == bullets
    assert state.explosions == explosions
    assert all(bullet.y < start for bullet in bullets)
    assert all(explosion.elapsed_time > 0 for explosion in explosions)


@pytest.mark.parametrize("strategy", [ColumnStrategy, RandomStrategy, RowStrategy])
def test_bullets_and_explosions_never_stand_still(strategy):
    """They move on every frame, including the last ones, whatever the ship does."""
    random.seed(1)
    previous: dict = {}
    for state, _ in Animator(_busy_graph(), strategy(), fps=25).iter_state_timeline():
        current = {("bullet", b.bullet_id): b.y for b in state.bullets}
        current |= {("explosion", e.explosion_id): e.elapsed_time for e in state.explosions}
        assert not [key for key in current if previous.get(key) == current[key]]
        previous = current
