"""Unit tests for app/scoring.py."""
from __future__ import annotations

import pytest

from app.models import CategoryScore
from app.scoring import RUBRIC_CATEGORIES, compute_total, format_scorecard


def test_compute_total_sums_all_categories() -> None:
    """Four categories scoring 3 each must total 12: none may be dropped."""
    categories = [
        CategoryScore(name=name, score=3, feedback="test") for name in RUBRIC_CATEGORIES
    ]
    assert len(categories) == 4
    assert compute_total(categories) == 12


# --- format_scorecard(): pin current behaviour before refactoring ----------
# Every summary band, tested at and just below each threshold.


def categories_with(scores: list[int]) -> list[CategoryScore]:
    return [
        CategoryScore(name=name, score=score, feedback="test")
        for name, score in zip(RUBRIC_CATEGORIES, scores)
    ]


@pytest.mark.parametrize(
    ("scores", "summary"),
    [
        ([5, 5, 5, 5], "Strong answer - full marks"),  # 20
        ([5, 5, 5, 4], "Strong answer"),  # 19
        ([4, 4, 4, 4], "Strong answer"),  # 16
        ([4, 4, 4, 3], "Solid, with gaps"),  # 15
        ([3, 3, 2, 2], "Solid, with gaps"),  # 10
        ([3, 2, 2, 2], "Needs work"),  # 9
        ([2, 1, 1, 1], "Needs work"),  # 5
        ([1, 1, 1, 1], "Needs significant work"),  # 4
        ([0, 0, 0, 0], "Needs significant work"),  # 0
    ],
)
def test_format_scorecard_summary_bands(scores: list[int], summary: str) -> None:
    card = format_scorecard(categories_with(scores))
    assert card.total == sum(scores)
    assert card.summary == summary


def test_format_scorecard_max_and_categories() -> None:
    categories = categories_with([3, 3, 3, 3])
    card = format_scorecard(categories)
    assert card.max == 20
    assert card.categories == categories
