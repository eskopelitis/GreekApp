"""Concept-level learning need vector (Phase E).

This module answers the practical question: "what should the learner work on
next, and why?" It ranks concept x dimension pairs using existing evidence:
FSRS decay, unresolved mistakes, lack of production, recognition/production
shallowness, and path-unblock leverage.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import math

from database import get_db, list_concept_mastery_rows
from pipeline import exercise_types

WEIGHTS = {
    "retrievability": 0.30,
    "error_pressure": 0.30,
    "untaught": 0.15,
    "shallowness": 0.15,
    "unblock": 0.10,
}

PRODUCTION_DIMS = {"speaking", "writing", "pronunciation"}


@dataclass
class NeedScore:
    concept_tag: str
    dimension: str
    score: float
    terms: dict[str, float] = field(default_factory=dict)
    reason: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {
            "concept_tag": self.concept_tag,
            "dimension": self.dimension,
            "need": round(self.score, 4),
            "terms": {k: round(v, 4) for k, v in self.terms.items()},
            "reason": self.reason,
        }


def _clamp01(v: float) -> float:
    return max(0.0, min(1.0, float(v or 0.0)))


def _parse_dt(value) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed
    except (TypeError, ValueError):
        return None


def retrievability(stability: float, last_review_at: str | None = None,
                   now: datetime | None = None) -> float:
    """Simple FSRS-compatible retrievability approximation.

    Stability is in days. If there is no review timestamp, unknown/low stability
    is treated as low retrievability.
    """
    stability = max(0.0, float(stability or 0.0))
    if stability <= 0:
        return 0.0
    last = _parse_dt(last_review_at)
    if not last:
        return _clamp01(stability / (stability + 7.0))
    now = now or datetime.now(timezone.utc)
    elapsed_days = max(0.0, (now - last).total_seconds() / 86400.0)
    return _clamp01(math.exp(-elapsed_days / max(stability, 0.1)))


def _term_reason(terms: dict[str, float]) -> dict:
    primary_key = max(terms, key=terms.get) if terms else "need"
    labels = {
        "retrievability": "memory is decaying",
        "error_pressure": "unresolved mistakes are blocking it",
        "untaught": "there is little production evidence",
        "shallowness": "recognition is ahead of production",
        "unblock": "it unlocks later path work",
    }
    return {
        "primary": labels.get(primary_key, "highest learning need"),
        "evidence": terms,
    }


def score_need(*, concept_tag: str, dimension: str, stability: float = 0.0,
               last_review_at: str | None = None, attempts: int = 0,
               production_attempts: int = 0, mistake_pressure: float = 0.0,
               unblock_value: float = 0.0) -> NeedScore:
    dim = exercise_types.dimension_key(dimension)
    r = retrievability(stability, last_review_at)
    terms = {
        "retrievability": 1.0 - r,
        "error_pressure": _clamp01(mistake_pressure),
        "untaught": 1.0 if production_attempts <= 0 and dim in PRODUCTION_DIMS else 0.0,
        "shallowness": 1.0 if attempts > 0 and production_attempts <= 0 and dim in PRODUCTION_DIMS else 0.0,
        "unblock": _clamp01(unblock_value),
    }
    total = sum(WEIGHTS[k] * terms[k] for k in WEIGHTS)
    return NeedScore(
        concept_tag=str(concept_tag or ""),
        dimension=dim,
        score=_clamp01(total),
        terms=terms,
        reason=_term_reason(terms),
    )


def _mistake_pressure() -> dict[tuple[str, str], float]:
    conn = get_db()
    rows = conn.execute("""
        SELECT concept_tag, dimension, COUNT(*) AS n, AVG(severity) AS sev
        FROM mistakes
        WHERE resolved = 0
        GROUP BY concept_tag, dimension
    """).fetchall()
    conn.close()
    pressure = {}
    for r in rows:
        key = (str(r["concept_tag"] or ""), exercise_types.dimension_key(r["dimension"]))
        # saturates around repeated/severe errors
        pressure[key] = _clamp01((float(r["n"] or 0) * float(r["sev"] or 0.5)) / 3.0)
    return pressure


def _unblock_values() -> dict[str, float]:
    """Approximate path leverage from Learn Path node order.

    The current backend path graph stores node keys, not canonical concept tags.
    Until Phase F has a richer graph, use the generated concept namespace
    ``learn.<node_key>`` and reward earlier nodes.
    """
    try:
        from pipeline import learn_path
        state = learn_path.path_state()
    except Exception:
        return {}

    ordered = []
    for unit in state.get("units") or []:
        for node in unit.get("nodes") or []:
            if node.get("status") != "completed":
                ordered.append(f"learn.{node.get('key')}")
    total = max(1, len(ordered) - 1)
    return {tag: (total - i) / total for i, tag in enumerate(ordered)}


def _seed_rows_from_attempts(existing: set[tuple[str, str]]) -> list[dict]:
    conn = get_db()
    rows = conn.execute("""
        SELECT concept_tag, mastery_dimension AS dimension,
               COUNT(*) AS attempts,
               SUM(CASE WHEN exercise_type IN ('speak','repeat','shadow','recall') THEN 1 ELSE 0 END) AS prod
        FROM exercise_attempts
        WHERE concept_tag != ''
        GROUP BY concept_tag, mastery_dimension
    """).fetchall()
    conn.close()
    out = []
    for r in rows:
        dim = exercise_types.dimension_key(r["dimension"])
        key = (str(r["concept_tag"] or ""), dim)
        if key in existing:
            continue
        out.append({
            "concept_tag": key[0],
            "dimension": dim,
            "stability": 0.0,
            "last_review_at": None,
            "attempts": int(r["attempts"] or 0),
            "production_attempts": int(r["prod"] or 0),
        })
    return out


def ranked_needs(limit: int = 20) -> list[dict]:
    records = list_concept_mastery_rows()
    seen = {
        (str(r.get("concept_tag") or ""), exercise_types.dimension_key(r.get("dimension")))
        for r in records
    }
    records.extend(_seed_rows_from_attempts(seen))

    mistakes = _mistake_pressure()
    unblock = _unblock_values()
    scores = []
    for r in records:
        concept = str(r.get("concept_tag") or "")
        dim = exercise_types.dimension_key(r.get("dimension"))
        scores.append(score_need(
            concept_tag=concept,
            dimension=dim,
            stability=float(r.get("stability") or 0),
            last_review_at=r.get("last_review_at"),
            attempts=int(r.get("attempts") or 0),
            production_attempts=int(r.get("production_attempts") or 0),
            mistake_pressure=mistakes.get((concept, dim), 0.0),
            unblock_value=unblock.get(concept, 0.0),
        ).as_dict())

    scores.sort(key=lambda x: x["need"], reverse=True)
    return scores[: max(0, int(limit or 20))]


def top_need() -> dict:
    needs = ranked_needs(limit=1)
    return needs[0] if needs else {}
