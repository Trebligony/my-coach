# CLAUDE.md — FDE Interview Prep Assistant

## What we're building
A small FastAPI app that runs mock Forward Deployed Engineer interviews: it serves
practice questions for four round types (decomposition, behavioral, system-design,
client-roleplay), scores a candidate's answer 0–5 on four rubric categories
(max 20), saves each result, and reports progress over time.
Favour **clarity over cleverness**: every line should be explainable in an interview.

Endpoints: `GET /health`, `/rounds`, `/questions?round=`, `POST /score`, `GET /progress`.

## Stack
- Python 3.11+, **FastAPI** (served by uvicorn), **Pydantic v2**
- Data: plain **JSON files** in `data/`, no database
- Scoring: an offline **mock** scorer, or the **OpenAI API** when `OPENAI_API_KEY`
  is set (model id lives in one constant, `app/config.MODEL_ID`)
- Tests: **pytest** with FastAPI's `TestClient`. Never call the network in a test
- Checks: **ruff** (rules E, F; line length 100) and **mypy**, both kept clean
- MCP: **fastmcp** serves `resources/` as the `interview-guides` server

## Project layout
- `app/main.py`: FastAPI app and route handlers only. Thin: validate, call, return
- `app/scoring.py`: all scoring logic (mock, OpenAI, totals, scorecard)
- `app/data.py`: the ONLY module that reads or writes files in `data/`
  (also holds `summarise_progress()`: aggregation, not scoring)
- `app/models.py`: every Pydantic request/response schema
- `app/config.py`: every setting and path (env vars are read here, nowhere else)
- `data/`: `questions.json` (question bank), `rubric.md` (scoring guide),
  `results.json` (saved scores, starts as `[]`)
- `resources/`: interview-prep guides (markdown), served by the MCP server
- `mcp/server.py`: the `interview-guides` MCP server (`list_guides`, `get_guide`);
  registered in `.mcp.json`
- `specs/`, `plans/`: written design for each feature (spec, task list, plan)
- `.claude/`: hooks, the `interview-coach` skill and the `/report` command
- `tests/`: pytest suite. `conftest.py` restores `data/results.json` after each test

## Conventions
- Type-hint everything; start each module with `from __future__ import annotations`.
- Every module and public function gets a short docstring saying what it does.
- Keep functions small and named for what they do; prefer flat code to nested ifs.
- File I/O goes through `app/data.py`; schemas go in `app/models.py`; settings and
  env vars go in `app/config.py`. Don't scatter these across the codebase.
- All LLM prompts live as named constants in `scoring.py`, never inline strings.
- No magic numbers: score thresholds and limits are named constants.
- The rubric categories exist in two places: `RUBRIC_CATEGORIES` in `scoring.py`
  and `data/rubric.md`. Change both together or neither.
- Errors: raise `HTTPException` with a clear `detail` message (e.g. 404 for an
  unknown round). Never leak a stack trace or raw exception text to the client.
- Tests run on the mock scorer. Any OpenAI call must be mockable and must not
  run in tests. The only code that talks to OpenAI is `scoring.request_scores()`;
  tests replace it, and `conftest.py` forces the mock and blocks real clients.
- Features start as a spec in `specs/NNN-name/` (spec.md + tasks.md); tests cite the
  acceptance criteria they cover (e.g. `# AC3`).
- Don't add a dependency without asking first; if agreed, add it to `requirements.txt`.

## Guardrails for you, the agent
- Before a change that touches more than one file or adds an endpoint, show the
  plan and wait for approval. Show the diff before applying non-trivial edits.
- Work in small steps: one feature → run → `pytest -q` → commit. Tests stay green
  between steps.
- When fixing a bug: write a failing test that reproduces it first, list ranked
  hypotheses, then change code.
- When refactoring: behaviour must not change; run tests before and after.
- Never read, print, or commit `.env` or any API key. Use `.env.example` for docs.
  (A hook blocks reads of `.env`; don't try to work around it.)
- A hook runs `ruff check app tests` and `mypy app` after every edit. If it
  reports a failure, fix the code; don't silence the check.
- Don't commit changes to `data/results.json` made by manual testing.
- Don't modify `tests/conftest.py`'s results-restore fixture or weaken existing
  tests to make new code pass.
- If something is ambiguous (scoring rules, response shapes), ask rather than guess.
- Keep this file true: if a change makes a line here wrong, update it in the same
  commit.

## How to run
```
python -m venv .venv
.venv\Scripts\activate            # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
uvicorn app.main:app --reload     # open http://127.0.0.1:8000/docs
pytest -q
ruff check app tests
mypy app
python mcp/server.py              # MCP server; waits on stdio for a client
```
Optional, for real scoring: copy `.env.example` to `.env`, set `OPENAI_API_KEY`, and start
uvicorn with `--env-file .env` (nothing else loads `.env`). Without a key the offline mock
is used, and `pytest` always uses the mock.
