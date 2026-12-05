# Plan: GET /progress

## Context
The app can serve questions but can't yet tell a candidate how they're doing.
`GET /progress` reads `data/results.json` and returns how many rounds have been
practised and the average total score. `POST /score` is still a stub and never
calls `data.save_result()`, so `results.json` is `[]` and **no record shape exists yet**.
This plan defines that shape, so `/score` can be built in M2 to write exactly
what `/progress` reads.

## 1. Files and changes

**`app/models.py`**: add a response schema:
- `ProgressResponse`: `rounds_practised: int`, `attempts: int`,
  `average_score: float | None`
- `rounds_practised` = number of *distinct* round types with at least one result
  (`"rounds"` means round types everywhere else in the app: `/rounds`, `?round=`).
- `attempts` = number of saved results. Cheap to add; it removes the ambiguity
  and gives the average its denominator.
- `average_score` = mean of each result's `total`, rounded to 1 dp; `None` when
  there are no results (not 0, which would read as "you scored zero").

**`app/data.py`**: add `load_results() -> list[dict]`, next to `save_result()`.
Reads `data/results.json`; returns `[]` if the file is missing. All disk access
stays in this module (CLAUDE.md convention).

**`app/main.py`**: add `@app.get("/progress") def get_progress() -> ProgressResponse`.
Thin handler: `data.load_results()` → compute → return. To keep `main.py` thin,
the small calculation could live in a helper `summarise_progress(results)` in
`app/data.py`, or in `scoring.py` if we treat it as scoring logic. Recommendation:
put it in `data.py` as a plain function. It's aggregation, not scoring.

**`tests/test_progress.py`** (new):
- **Note: write one test for this endpoint.** Call `GET /progress` through
  `TestClient` (as `tests/test_basic.py` does). Seed `results.json` with 3 records
  across 2 rounds, one round repeated (totals 10, 14, 15). Assert status 200 and
  `rounds_practised=2, attempts=3, average_score=13.0`.
- Plus the small empty-file test from Order step 4 (guards the divide-by-zero).
- Seed data by writing `results.json` directly. The autouse fixture in
  `tests/conftest.py` restores it after each test, so that's safe.

**Record contract** (documented in the `save_result` docstring, used by M2's `/score`):
`{"round": str, "question_id": str, "total": int, "max": int}` (scorecard
categories optional).

## 2. Order
1. Agree the record shape and the response shape (this plan).
2. `ProgressResponse` in `models.py`.
3. `load_results()` + `summarise_progress()` in `data.py`.
4. **Handle the empty case so we never divide by zero.** In `summarise_progress()`,
   check `if not results:` *before* any averaging and return
   `rounds_practised=0, attempts=0, average_score=None` straight away. Do the same
   when every record is skipped as invalid, so the divisor is never 0. A missing
   `results.json` reaches this path too, because `load_results()` returns `[]`.
   Test: with `results.json` = `[]`, `GET /progress` returns 200 with those values.
5. Write the endpoint test in `tests/test_progress.py`. It fails: the route doesn't exist yet.
6. Add the route in `main.py`. The tests pass.
7. `pytest -q` (all green), manual check at `/docs`, commit.

## 3. What could break or is easy to get wrong
- **Empty results → ZeroDivisionError** on the average. Handled by Order step 4.
- **"Rounds" ambiguity**: attempts vs distinct round types (see above).
- **Totals are wrong today**: `compute_total()` drops the first category
  (`scoring.py:51`). Any results saved before the M2 fix would carry low totals,
  and `/progress` would faithfully average wrong numbers. Fix the bug before
  real results exist, or recompute from stored categories.
- **Malformed records**: a record missing `total` (e.g. hand-edited file) → KeyError → 500.
  Skip invalid records, or validate with a Pydantic model and fail clearly.
- **Corrupt/missing JSON file**: `json.loads` raises. Missing file → treat as `[]`;
  corrupt file → structured 500 with a clear message, no stack trace (CLAUDE.md).
- **Tests leaking state**: tests that write `results.json` rely on the conftest
  restore fixture; don't bypass it, and don't commit a modified `results.json`.
- **Float noise**: `13.333333…` in responses. Round to 1 dp in one place.
- **Mixed `max` values**: if a rubric ever changes, averaging raw totals with
  different maxima is misleading. Out of scope for now; all scores are out of 20.

## 4. Single riskiest assumption
**That `results.json` records will contain a `round` and an integer `total`.**
Nothing writes the file yet: `/score` is a stub and `save_result()` has no caller.
`/progress` is being built against a format that doesn't exist. If M2's `/score`
saves something different (e.g. only categories, or a nested `scorecard.total`),
`/progress` breaks or returns wrong numbers silently. De-risk: pin the record
shape now (docstring + a test that saves via the real `/score` and reads via
`/progress`, once `/score` is built in M2).

## Verification
- `pytest -q`: the existing 3 tests plus the new progress tests pass.
- `uvicorn app.main:app --reload` → `/docs` shows `GET /progress`; with empty
  `results.json` it returns `{"rounds_practised": 0, "attempts": 0, "average_score": null}`.
- Paste two sample records into `results.json`, re-call, confirm the numbers, then
  restore the file to `[]` (`git checkout data/results.json`).
- `git status`: only the intended files changed.
