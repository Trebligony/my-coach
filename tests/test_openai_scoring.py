"""Tests for the OpenAI scorer in app/scoring.py. None of them call the network."""
from __future__ import annotations

from app import scoring


def test_tests_run_on_the_mock_scorer() -> None:
    """conftest forces the mock, so a key in the shell never sends test answers to OpenAI."""
    assert scoring.USE_MOCK is True
