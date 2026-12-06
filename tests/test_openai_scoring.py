"""Tests for the OpenAI scorer in app/scoring.py. None of them call the network."""
from __future__ import annotations

import pytest
from pydantic import ValidationError

from app import scoring
from app.models import ModelScoring


def test_tests_run_on_the_mock_scorer() -> None:
    """conftest forces the mock, so a key in the shell never sends test answers to OpenAI."""
    assert scoring.USE_MOCK is True


# --- Step 2: the reply schema -----------------------------------------------


def test_model_reply_parses_from_json() -> None:
    reply = ModelScoring.model_validate_json(
        '{"categories": [{"name": "Decomposition", "score": 4, "feedback": "Clear."}]}'
    )
    assert reply.categories[0].name == "Decomposition"
    assert reply.categories[0].score == 4
    assert reply.categories[0].feedback == "Clear."


def test_model_reply_rejects_a_missing_field() -> None:
    with pytest.raises(ValidationError):
        ModelScoring.model_validate_json('{"categories": [{"name": "Decomposition", "score": 4}]}')


def test_model_reply_rejects_a_non_integer_score() -> None:
    with pytest.raises(ValidationError):
        ModelScoring.model_validate_json(
            '{"categories": [{"name": "Decomposition", "score": "high", "feedback": "f"}]}'
        )
