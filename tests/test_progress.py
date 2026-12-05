"""Tests for GET /progress (specs/001-progress-endpoint)."""
from __future__ import annotations

from app.models import ProgressResponse


# --- T1: response schema ---------------------------------------------------


def test_progress_response_allows_null_average() -> None:
    progress = ProgressResponse(rounds_practised=0, attempts=0, average_score=None)
    assert progress.average_score is None


def test_progress_response_serialises_to_spec_keys() -> None:
    progress = ProgressResponse(rounds_practised=2, attempts=3, average_score=13.0)
    assert progress.model_dump() == {
        "rounds_practised": 2,
        "attempts": 3,
        "average_score": 13.0,
    }
