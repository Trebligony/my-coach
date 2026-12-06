# FDE Interview Prep Assistant · checkpoint `00-start`

**Setup.** This folder is the **starting point**: copy it to `my-coach/` and build from here.

A small FastAPI app that runs mock forward-deployed-engineer interviews and scores answers against a rubric. It's the Part A practice app for the *AI-Assisted Coding with Claude Code* session. The step-by-step tasks are in `TASKS.md` at the root of the repo.

## Status

Everything this checkpoint set up on purpose is now built:

- ✅ the `compute_total()` bug is fixed, with a test
- ✅ `format_scorecard()` is refactored (flat summary bands)
- ✅ `CLAUDE.md` is written and kept up to date
- ✅ `POST /score` scores and saves each result; `GET /progress` reports on them
- ✅ scoring uses the offline mock, or OpenAI when `OPENAI_API_KEY` is set

## Run it

If you followed the repo's Quick start, the virtual environment already exists at the repo root: just activate it. Otherwise, from this folder:

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest -q                         # all pass; none of them call the network
uvicorn app.main:app --reload     # open http://127.0.0.1:8000/docs
```

No API key needed: without one, scoring uses an offline mock. For real scoring, copy `.env.example` to `.env`, add an OpenAI key, and start the server with `uvicorn app.main:app --reload --env-file .env`. The app only reads the key from the environment; nothing else loads `.env`. If OpenAI is unavailable, `POST /score` returns 502 and saves nothing. (Claude Code signs in separately, with your Anthropic account.)

## Endpoints

| Endpoint | State |
|---|---|
| `GET /health`, `GET /rounds`, `GET /questions` | ✅ working |
| `POST /score` | ✅ working: mock scorer, or OpenAI with a key (502 if OpenAI fails) |
| `GET /progress` | ✅ working |

## Project layout

| Path | What it does |
|---|---|
| `app/main.py` | FastAPI routes |
| `app/models.py` | Pydantic schemas: the shape of every request and response |
| `app/data.py` | Loads `questions.json` and `rubric.md`; saves results |
| `app/scoring.py` | The scoring logic (mock scorer, or OpenAI when a key is set) |
| `app/config.py` | Model id, paths, the mock/real switch |
| `data/` | `questions.json`, `rubric.md` (four categories × 5 points), `results.json` |
| `resources/` | Interview guides in Markdown (served over MCP from M4) |
| `tests/` | pytest |

**Next:** M1 · Understand & Plan.
