"""Unit tests for app/scoring.py."""
from __future__ import annotations

from app.models import CategoryScore
from app.scoring import RUBRIC_CATEGORIES, compute_total


def test_compute_total_sums_all_categories() -> None:
    """Four categories scoring 3 each must total 12: none may be dropped."""
    categories = [
        CategoryScore(name=name, score=3, feedback="test") for name in RUBRIC_CATEGORIES
    ]
    assert len(categories) == 4
    assert compute_total(categories) == 12
