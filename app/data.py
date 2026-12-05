"""Load the question bank and rubric, and read/write results.

All disk access lives here, so the rest of the app never touches JSON files
directly. If storage ever moved to a database, this is the only file to change.
"""
from __future__ import annotations

import json

from .config import DATA_DIR
from .models import ProgressResponse, Question


def load_rounds() -> list[str]:
    """Return the available round types, derived from the question bank."""
    questions = load_questions()
    # dict.fromkeys keeps first-seen order and drops duplicates.
    return list(dict.fromkeys(q.round for q in questions))


def load_questions(round: str | None = None) -> list[Question]:
    """Load all questions, optionally filtered to a single round."""
    raw = json.loads((DATA_DIR / "questions.json").read_text(encoding="utf-8"))
    questions = [Question(**item) for item in raw]
    if round is not None:
        questions = [q for q in questions if q.round == round]
    return questions


def load_rubric() -> str:
    """Return the scoring rubric as markdown text."""
    return (DATA_DIR / "rubric.md").read_text(encoding="utf-8")


def save_result(record: dict) -> None:
    """Append one scored result to data/results.json.

    Record shape (GET /progress reads it; see specs/001-progress-endpoint):
        {"round": str, "question_id": str, "total": int, "max": int,
         "categories": [{"name", "score", "max", "feedback"}], "summary": str}
    """
    path = DATA_DIR / "results.json"
    results = json.loads(path.read_text(encoding="utf-8"))
    results.append(record)
    path.write_text(json.dumps(results, indent=2), encoding="utf-8")


def load_results() -> list[dict]:
    """Return every saved result from data/results.json, or [] if the file doesn't exist."""
    path = DATA_DIR / "results.json"
    if not path.exists():
        return []
    results: list[dict] = json.loads(path.read_text(encoding="utf-8"))
    return results


def is_valid_result(record: object) -> bool:
    """A result counts only if it has a round and an integer total."""
    if not isinstance(record, dict) or "round" not in record:
        return False
    total = record.get("total")
    return isinstance(total, int) and not isinstance(total, bool)


def summarise_progress(results: list[dict]) -> ProgressResponse:
    """Count rounds practised and attempts, and average the totals.

    Invalid records are skipped. With no valid records the average is None:
    we return before averaging, so there is never a division by zero.
    """
    valid = [record for record in results if is_valid_result(record)]
    if not valid:
        return ProgressResponse(rounds_practised=0, attempts=0, average_score=None)
    average = sum(record["total"] for record in valid) / len(valid)
    return ProgressResponse(
        rounds_practised=len({record["round"] for record in valid}),
        attempts=len(valid),
        average_score=round(average, 1),
    )
