"""Tests for GET /progress (specs/001-progress-endpoint)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from app import data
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


# --- T2: load_results() ----------------------------------------------------
# These point DATA_DIR at a temporary folder, so the real data/results.json is
# never read or written.


def test_load_results_missing_file_returns_empty_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(data, "DATA_DIR", tmp_path)
    assert data.load_results() == []


def test_load_results_returns_saved_records(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    records = [
        {"round": "decomposition", "question_id": "dec-01", "total": 10, "max": 20},
        {"round": "behavioral", "question_id": "beh-01", "total": 15, "max": 20},
    ]
    (tmp_path / "results.json").write_text(json.dumps(records), encoding="utf-8")
    monkeypatch.setattr(data, "DATA_DIR", tmp_path)
    assert data.load_results() == records
