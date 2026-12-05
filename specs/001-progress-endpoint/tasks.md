# Tasks: Spec 001 GET /progress

Spec: `spec.md` (criteria referenced as AC1–AC8). One task = one small diff = one commit.
Each ends with `pytest -q` green and ruff/mypy clean.

| # | Task | Files | Depends on | Covers |
|---|---|---|---|---|
| T1 | Response schema | `app/models.py` | — | the response shape |
| T2 | Load results | `app/data.py` | — | AC2 |
| T3 | Summarise progress | `app/data.py` | T1 | AC1, AC3–AC6 |
| T4 | GET /progress route | `app/main.py` | T2, T3 | AC1, AC3, AC8 |
| T5 | /score saves the record | `app/main.py`, `app/data.py` | — | AC7, the record format |

T1, T2 and T5 can be done in any order. T3 is pure logic and is reviewable without HTTP.

---

## T1: `ProgressResponse` schema
**Change:** add `ProgressResponse(rounds_practised: int, attempts: int, average_score: float | None)`
to `app/models.py`, with a one-line comment per field.
**Test** (`tests/test_progress.py`): it accepts `average_score=None`, and it serialises to the
exact JSON keys in the spec.
**Done when:** the model exists and nothing else changed.

## T2: `data.load_results()`
**Change:** add `load_results() -> list[dict]` to `app/data.py`. Returns the parsed
`results.json`, or `[]` when the file doesn't exist.
**Test:** point `app.data.DATA_DIR` at `tmp_path` (monkeypatch).
- no file → `[]`
- a file with 2 records → those 2 records
**Done when:** the real `data/results.json` is never touched by these tests.

## T3: `data.summarise_progress(results)`
**Change:** a pure function, list of dicts → `ProgressResponse`. Skip invalid records
(no `round`, or a `total` that isn't an int). If no valid records are left, return
`0, 0, None` **before** averaging. Round the average to 1 dp.
**Tests** (no file I/O, plain lists):
- `[]` → `0, 0, None` (AC1)
- totals 10/14 decomposition + 15 behavioral → `2, 3, 13.0` (AC3)
- the same round twice → counted once in `rounds_practised` (AC4)
- totals 10, 10, 11 → `10.3` (AC5)
- one invalid record mixed in → skipped; all invalid → `0, 0, None` (AC6)
**Done when:** every listed case passes and no `ZeroDivisionError` is possible.

## T4: `GET /progress` route
**Change:** in `app/main.py`, a thin handler that returns
`data.summarise_progress(data.load_results())`, typed `-> ProgressResponse`.
**Tests** (`TestClient`; seed `data/results.json` directly, conftest restores it):
- `[]` → `200` and the AC1 body
- 3 seeded records → `200` and the AC3 body
**Done when:** `/progress` appears in `/docs` (AC8) and the handler contains no logic.

## T5: `POST /score` saves a record `/progress` can read
**Change:** wire `/score` to `scoring.score_answer()`. Return 404 for a `question_id` that isn't
in the given round. Save `{"round", "question_id", **scorecard}` with `data.save_result()`.
Document the record format in the `save_result` docstring.
**Tests:**
- a valid post → `200`, exactly one record saved with the right `round` and `total`
- an unknown question → `404`, nothing saved
- after T4: post once, then `GET /progress` → `attempts == 1` (AC7)
**Done when:** the saved record matches the spec's "What it reads" format.
