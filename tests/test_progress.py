"""Tests for GET /progress (specs/001-progress-endpoint)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import data
from app.main import app
from app.models import ProgressResponse

client = TestClient(app)
RESULTS = Path(__file__).resolve().parents[1] / "data" / "results.json"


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


# --- T3: summarise_progress() ----------------------------------------------
# Pure function: plain lists in, ProgressResponse out. No files, no HTTP.


def result(round: str, total: object) -> dict:
    """A minimal saved result for these tests."""
    return {"round": round, "question_id": "q", "total": total, "max": 20}


def test_summarise_empty_returns_zero_and_null_average() -> None:  # AC1
    assert data.summarise_progress([]) == ProgressResponse(
        rounds_practised=0, attempts=0, average_score=None
    )


def test_summarise_counts_rounds_and_averages_totals() -> None:  # AC3
    results = [
        result("decomposition", 10),
        result("decomposition", 14),
        result("behavioral", 15),
    ]
    assert data.summarise_progress(results) == ProgressResponse(
        rounds_practised=2, attempts=3, average_score=13.0
    )


def test_summarise_repeated_round_counts_once() -> None:  # AC4
    progress = data.summarise_progress([result("behavioral", 8), result("behavioral", 12)])
    assert progress.rounds_practised == 1
    assert progress.attempts == 2


def test_summarise_rounds_average_to_one_decimal() -> None:  # AC5
    results = [result("decomposition", 10), result("decomposition", 10), result("behavioral", 11)]
    assert data.summarise_progress(results).average_score == 10.3


def test_summarise_skips_invalid_records() -> None:  # AC6
    results = [
        result("decomposition", 12),
        {"question_id": "q", "total": 20},  # no round
        result("behavioral", "high"),  # non-integer total
        result("behavioral", None),  # missing total
    ]
    assert data.summarise_progress(results) == ProgressResponse(
        rounds_practised=1, attempts=1, average_score=12.0
    )


def test_summarise_all_invalid_matches_empty_case() -> None:  # AC6 + AC1
    results = [{"total": 10}, result("behavioral", 9.5)]
    assert data.summarise_progress(results) == ProgressResponse(
        rounds_practised=0, attempts=0, average_score=None
    )


# --- T4: GET /progress route ------------------------------------------------
# These write the real data/results.json; the autouse fixture in conftest.py
# restores it after each test.


def write_results(records: list[dict]) -> None:
    RESULTS.write_text(json.dumps(records), encoding="utf-8")


def test_get_progress_empty() -> None:  # AC1
    write_results([])
    resp = client.get("/progress")
    assert resp.status_code == 200
    assert resp.json() == {"rounds_practised": 0, "attempts": 0, "average_score": None}


def test_get_progress_counts_and_average() -> None:  # AC3
    write_results([
        result("decomposition", 10),
        result("decomposition", 14),
        result("behavioral", 15),
    ])
    resp = client.get("/progress")
    assert resp.status_code == 200
    assert resp.json() == {"rounds_practised": 2, "attempts": 3, "average_score": 13.0}


def test_progress_is_listed_in_api_docs() -> None:  # AC8
    assert "/progress" in client.get("/openapi.json").json()["paths"]


# --- T5: POST /score saves a record /progress can read ----------------------

ANSWER = "Clarify the data first.\nScope a 4-week pilot.\nRiskiest assumption: data quality."


def saved_results() -> list[dict]:
    loaded: list[dict] = json.loads(RESULTS.read_text(encoding="utf-8"))
    return loaded


def test_score_saves_one_record_in_spec_shape() -> None:
    write_results([])
    resp = client.post(
        "/score", json={"round": "decomposition", "question_id": "dec-01", "answer": ANSWER}
    )
    assert resp.status_code == 200
    body = resp.json()
    saved = saved_results()
    assert len(saved) == 1
    record = saved[0]
    assert record["round"] == "decomposition"
    assert record["question_id"] == "dec-01"
    assert record["total"] == body["total"]
    assert record["max"] == 20
    assert record["total"] == sum(c["score"] for c in record["categories"])


def test_score_unknown_question_returns_404_and_saves_nothing() -> None:
    write_results([])
    resp = client.post(
        "/score", json={"round": "decomposition", "question_id": "nope", "answer": ANSWER}
    )
    assert resp.status_code == 404
    assert saved_results() == []


def test_score_then_progress_round_trip() -> None:  # AC7
    write_results([])
    client.post(
        "/score", json={"round": "behavioral", "question_id": "beh-01", "answer": ANSWER}
    )
    assert client.get("/progress").json()["attempts"] == 1


# --- Follow-up: a missing results.json, end to end -------------------------
# These delete the real data/results.json; conftest.py writes it back afterwards.


def test_get_progress_missing_file_matches_empty_case() -> None:  # AC2
    RESULTS.unlink()
    resp = client.get("/progress")
    assert resp.status_code == 200
    assert resp.json() == {"rounds_practised": 0, "attempts": 0, "average_score": None}


def test_score_creates_results_file_when_missing() -> None:
    RESULTS.unlink()
    resp = client.post(
        "/score", json={"round": "decomposition", "question_id": "dec-01", "answer": ANSWER}
    )
    assert resp.status_code == 200
    saved = saved_results()
    assert len(saved) == 1
    assert saved[0]["question_id"] == "dec-01"
