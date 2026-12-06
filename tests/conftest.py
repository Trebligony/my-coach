"""Shared test setup.

POST /score saves every scored answer to data/results.json. Without this fixture, every
test run would change that tracked file, and the change would show up in `git status`
(and, in Module 5, in what /ship offers to commit). So each test gets the file back
exactly as it was.

Every test also runs on the mock scorer (force_mock_scorer), and creating a real OpenAI
client is blocked (block_real_openai_client), so no test can call OpenAI.
"""
from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest

from app import scoring

RESULTS = Path(__file__).resolve().parents[1] / "data" / "results.json"


@pytest.fixture(autouse=True)
def keep_results_file_unchanged() -> Iterator[None]:
    original = RESULTS.read_bytes() if RESULTS.exists() else None
    yield
    if original is not None:
        RESULTS.write_bytes(original)


@pytest.fixture(autouse=True)
def force_mock_scorer(monkeypatch: pytest.MonkeyPatch) -> None:
    """Run every test on the mock scorer, even if OPENAI_API_KEY is set in the shell.

    USE_MOCK is read from the environment once, at import time. Without this, a
    developer with a key set would send test answers to OpenAI.
    """
    monkeypatch.setattr(scoring, "USE_MOCK", True)


@pytest.fixture(autouse=True)
def block_real_openai_client(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make creating a real OpenAI client fail, so no test can reach the network by accident.

    A test that needs a client installs its own fake over this one.
    """

    def refuse(**kwargs: object) -> None:
        raise AssertionError("A test tried to create a real OpenAI client")

    monkeypatch.setattr(scoring, "OpenAI", refuse)
