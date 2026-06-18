"""Learner ability estimation for concept x dimension.

This is the live-app counterpart to the Phase-B simulation policy's Elo-lite
ability estimate. It reads existing durable evidence; it does not create a new
source of truth.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from database import get_db
from pipeline import difficulty, exercise_types

K_ELO = 0.30
THETA_MIN = -1.5
THETA_MAX = 1.6


@dataclass
class AbilityEstimate:
    concept_tag: str
    dimension: str
    theta: float = 0.0
    attempts: int = 0
    avg_score: float = 0.0
    last_score: float = 0.0

    @property
    def target_core(self) -> float:
        return difficulty.target_difficulty(self.theta)

    @property
    def target_warmup(self) -> float:
        return difficulty.warmup_difficulty(self.theta)

    @property
    def target_stretch(self) -> float:
        return difficulty.stretch_difficulty(self.theta)


def expected_success(theta: float, item_difficulty: float,
                     discrimination: float = difficulty.DISCRIMINATION) -> float:
    return 1.0 / (1.0 + math.exp(-discrimination * (float(theta) - float(item_difficulty))))


def update_theta(theta: float, score: float, item_difficulty: float,
                 k: float = K_ELO) -> float:
    outcome = max(0.0, min(1.0, float(score or 0.0) / 100.0))
    expected = expected_success(theta, item_difficulty)
    return max(THETA_MIN, min(THETA_MAX, float(theta or 0.0) + k * (outcome - expected)))


def estimate_from_attempts(rows: list[dict], *, concept_tag: str = "",
                           dimension: str = "") -> AbilityEstimate:
    theta = 0.0
    total = 0.0
    count = 0
    last = 0.0

    for row in rows or []:
        if not isinstance(row, dict):
            continue
        ex_type = row.get("exercise_type") or row.get("type") or row.get("skill_type") or "choose_meaning"
        dim = exercise_types.dimension_key(
            row.get("dimension") or row.get("mastery_dimension") or exercise_types.mastery_dimension(ex_type)
        )
        ex = {
            "type": ex_type,
            "dimension": dim,
            "greek": row.get("greek") or "",
            "english": row.get("english") or "",
            "prompt": row.get("prompt") or "",
            "answer": row.get("correct_answer") or row.get("answer") or "",
            "choices": row.get("choices") or [],
        }
        item_b = float(row.get("item_difficulty") or row.get("difficulty") or difficulty.estimate_exercise_difficulty(ex))
        score = max(0.0, min(100.0, float(row.get("score") or row.get("last_score") or 0.0)))
        theta = update_theta(theta, score, item_b)
        total += score
        count += 1
        last = score

    return AbilityEstimate(
        concept_tag=concept_tag,
        dimension=exercise_types.dimension_key(dimension),
        theta=round(theta, 3),
        attempts=count,
        avg_score=round(total / count, 1) if count else 0.0,
        last_score=round(last, 1),
    )


def estimate(concept_tag: str, dimension: str, *, limit: int = 200) -> AbilityEstimate:
    """Estimate ability from the existing attempt ledgers.

    Uses both per-exercise rows and curriculum-attempt rows, newest ``limit`` rows
    overall, then replays them oldest-to-newest for the Elo update.
    """
    concept = str(concept_tag or "")[:160]
    dim = exercise_types.dimension_key(dimension)
    conn = get_db()
    c = conn.cursor()
    rows = []
    rows.extend(dict(r) for r in c.execute("""
        SELECT created_at, concept_tag, mastery_dimension AS dimension,
               exercise_type, greek, prompt, correct_answer, score
        FROM exercise_attempts
        WHERE concept_tag = ?
          AND (? = '' OR mastery_dimension = ? OR mastery_dimension = ?)
        ORDER BY created_at DESC
        LIMIT ?
    """, (concept, dim, dim, f"{dim}_mastery", limit)).fetchall())
    rows.extend(dict(r) for r in c.execute("""
        SELECT created_at, concept_tag, dimension, skill_type AS exercise_type,
               greek, english, correct_answer, score
        FROM curriculum_attempts
        WHERE concept_tag = ?
          AND (? = '' OR dimension = ?)
        ORDER BY created_at DESC
        LIMIT ?
    """, (concept, dim, dim, limit)).fetchall())
    conn.close()

    rows.sort(key=lambda r: r.get("created_at") or "")
    return estimate_from_attempts(rows[-limit:], concept_tag=concept, dimension=dim)
