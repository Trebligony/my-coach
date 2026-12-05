# Spec 001: GET /progress

Plan: `plans/001-progress-endpoint-plan.md`

## Why
A candidate can score answers but can't see how they're doing over time.
`GET /progress` gives a one-glance summary: how much they've practised and
their average score.

## What it reads
- `data/results.json` via `data.load_results()`. Read-only; never writes.
- Each record: `{"round": str, "question_id": str, "total": int, "max": int, ...}`,
  as saved by `POST /score`.
- A record counts only if it has a `round` and an integer `total`; others are skipped.

## What it returns
`200 OK`, body `ProgressResponse`:

| Field | Type | Meaning |
|---|---|---|
| `rounds_practised` | int | Distinct round types with at least one valid result |
| `attempts` | int | Number of valid results |
| `average_score` | float \| null | Mean `total` of valid results, rounded to 1 dp; `null` if there are none |

Example: `{"rounds_practised": 2, "attempts": 3, "average_score": 13.0}`

## Acceptance criteria
1. **Empty:** `results.json` is `[]` → `200`, `{"rounds_practised": 0, "attempts": 0, "average_score": null}`.
   No division by zero.
2. **Missing file:** same response as empty.
3. **Counts and average:** totals 10 and 14 in `decomposition` and 15 in `behavioral` → `rounds_practised: 2`,
   `attempts: 3`, `average_score: 13.0`.
4. **Repeated round** counts once in `rounds_practised` and every time in `attempts`.
5. **Rounding:** totals 10, 10, 11 → `average_score: 10.3`.
6. **Invalid records** (no `round`, or a non-integer `total`) are skipped. If all are invalid, the result
   matches criterion 1.
7. **Round trip:** after one successful `POST /score`, `attempts` is 1.
8. Shows up in `/docs`. Tests never call the network and leave `results.json` unchanged.

## Out of scope
- Per-category or per-round breakdowns (`/report` covers the weakest category).
- Filtering by date, user or round; pagination.
- Multiple users or authentication: there is one shared results file.
- Recomputing or correcting stored totals. Results are trusted as saved.
- Normalising different `max` values. Every result is assumed to be out of 20.
- Graceful handling of a corrupt (unparseable) `results.json`: it fails as a server error.
