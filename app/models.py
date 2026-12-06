"""Pydantic schemas — the shape of every request and response.

Pydantic validates data at the edges of the app, so the rest of the code can
trust the values it is handed.
"""
from __future__ import annotations

from pydantic import BaseModel


class Question(BaseModel):
    """One interview question."""

    id: str
    round: str
    prompt: str


class ScoreRequest(BaseModel):
    """Body of POST /score."""

    round: str
    question_id: str
    answer: str


class CategoryScore(BaseModel):
    """The score for a single rubric category (0..5)."""

    name: str
    score: int
    max: int = 5
    feedback: str


class ScoreResponse(BaseModel):
    """The full scorecard returned by POST /score."""

    total: int
    max: int
    categories: list[CategoryScore]
    summary: str


class ProgressResponse(BaseModel):
    """Body of GET /progress (see specs/001-progress-endpoint/spec.md)."""

    rounds_practised: int  # distinct round types with at least one valid result
    attempts: int  # number of valid results
    average_score: float | None  # mean total, 1 dp; None when there are no results


class ModelCategoryScore(BaseModel):
    """One category as OpenAI returns it. scoring.py checks the values before using them."""

    name: str
    score: int
    feedback: str


class ModelScoring(BaseModel):
    """OpenAI's whole reply: one entry per rubric category."""

    categories: list[ModelCategoryScore]
