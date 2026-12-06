"""FastAPI app for the FDE Interview Prep Assistant.

Run it:
    uvicorn app.main:app --reload
Then open http://127.0.0.1:8000/docs  -- the interactive API page is our "UI".
"""
from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException

from . import data, scoring
from .models import ProgressResponse, Question, ScoreRequest, ScoreResponse

app = FastAPI(title="FDE Interview Prep Assistant")
logger = logging.getLogger(__name__)

# What the client is told when scoring fails. The cause goes to the server log only.
SCORING_UNAVAILABLE_DETAIL = "Scoring is unavailable right now. Please try again."


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check."""
    return {"status": "ok"}


@app.get("/rounds")
def get_rounds() -> list[str]:
    """List the available interview round types."""
    return data.load_rounds()


@app.get("/questions")
def get_questions(round: str) -> list[Question]:
    """Return the questions for one round, e.g. /questions?round=decomposition."""
    questions = data.load_questions(round=round)
    if not questions:
        raise HTTPException(status_code=404, detail=f"No questions for round '{round}'")
    return questions


@app.post("/score")
def post_score(request: ScoreRequest) -> ScoreResponse:
    """Score a candidate's answer against the rubric, save it, return the scorecard."""
    questions = {q.id: q for q in data.load_questions(round=request.round)}
    question = questions.get(request.question_id)
    if question is None:
        raise HTTPException(
            status_code=404,
            detail=f"No question '{request.question_id}' in round '{request.round}'",
        )
    try:
        scorecard = scoring.score_answer(question.prompt, request.answer)
    except scoring.ScoringError as error:
        logger.error("Scoring failed: %s", error)
        raise HTTPException(status_code=502, detail=SCORING_UNAVAILABLE_DETAIL) from None
    data.save_result(
        {"round": request.round, "question_id": request.question_id, **scorecard.model_dump()}
    )
    return scorecard


@app.get("/progress")
def get_progress() -> ProgressResponse:
    """Rounds practised, attempts and average total score across saved results."""
    return data.summarise_progress(data.load_results())
