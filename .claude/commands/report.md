---
description: Summarise practice progress from data/results.json (rounds, average /20, weakest category, next focus)
allowed-tools: Read
---

Read `data/results.json` and write a short progress report. Don't change any files.

Each record should look like:
`{"round", "question_id", "total", "max", "categories": [{"name", "score", "max", "feedback"}], "summary"}`.

## If there are no results
If the file is missing, empty, or is `[]`, reply only:
"No results yet. Score an answer with `POST /score` (or the interview-coach skill) first."
Then stop.

## Otherwise, report these four things

1. **Rounds practised:** the number of saved results, plus a breakdown by round
   type (e.g. "5 rounds: decomposition ×3, behavioral ×2").
2. **Average total:** the mean of each record's `total`, as `N.N / 20`.
   Only use records with a numeric `total`.
3. **Weakest rubric category:** average each category's `score` across all records
   that have `categories`, and name the lowest (show its average, e.g. `2.3 / 5`).
   If two tie, name both. If no record has `categories`, say the category
   breakdown isn't available.
4. **Focus next:** one concrete thing to practise, aimed at the weakest category
   (and at the round type where it scores lowest, if that's clear). One sentence.

Format: a heading `## Practice report`, then the four items as a short list.
Mention how many records were skipped as invalid, if any. Do the arithmetic
carefully: the totals are sums of all four category scores.
