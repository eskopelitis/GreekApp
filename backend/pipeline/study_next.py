"""Study Next intelligence (Phase 6) — smarter recommendations.

This module gives the Home → Study Next recommendation real learning-science
teeth:

- **Dimension weighting**: the learner's weakest skill dimension gets more
  exercise weight (inverse-normalised ``avg_stability`` per dimension).
- **Interleaving**: new material is mixed with ~30 % review items from concepts
  mastered 1-4 weeks ago (well-established retention research).
- **Session context**: the last session's length + dimension profile + greeting
  state nudge the next recommendation (a long grammar drill → lighter next pick).
- **Structured reason**: recommendations carry a ``{primary, secondary,
  evidence}`` object so the UI can answer "Why am I doing this?"
- **Daily review cap**: FSRS due words are limited to a configurable daily cap
  (default 25); overflow defers to tomorrow.
"""
from __future__ import annotations

import math
import json
from datetime import date, timedelta

from database import (
    avg_stability,
    get_due_words,
    list_concept_mastery_rows,
    last_session_context,
)

DAILY_REVIEW_CAP = 25
DEFAULT_DIMENSIONS = ["vocabulary", "grammar", "pronunciation", "listening", "reading", "speaking", "writing"]


# ── Dimension weights ───────────────────────────────────────────────────────


def dimension_weights() -> dict[str, float]:
    """Compute per-dimension priority weights by inverting + normalising the
    average FSRS stability.

    The weakest dimension (lowest stability) gets the most weight.  A small
    epsilon (0.1) keeps the inversion stable and prevents division by zero
    when there is no data for a dimension yet."""
    raw: dict[str, float] = {}
    for dim in DEFAULT_DIMENSIONS:
        stab = avg_stability(dim)
        # Invert: lower stability → higher weight.
        raw[dim] = 1.0 / (stab + 0.1)

    total = sum(raw.values())
    if total <= 0:
        return {dim: 1.0 / len(DEFAULT_DIMENSIONS) for dim in DEFAULT_DIMENSIONS}

    return {dim: round(v / total, 4) for dim, v in raw.items()}


def weakest_dimension() -> str:
    """Return the dimension the learner needs most work on (lowest stability)."""
    weights = dimension_weights()
    return max(weights, key=weights.get)


# ── Interleaving ─────────────────────────────────────────────────────────────


def interleave_pool(new_items: list[dict], count: int = 10,
                    interleave_ratio: float = 0.3) -> list[dict]:
    """Mix ~30 % review items from concepts mastered 1-4 weeks ago into the
    candidate pool so old material doesn't decay.

    Returns up to `count` items, roughly (1-ratio) new + (ratio) review."""
    review_items: list[dict] = []

    # Query concepts mastered 7-28 days ago (stability > 0.5 threshold).
    try:
        cutoff_old = (date.today() - timedelta(days=28)).isoformat()
        cutoff_new = (date.today() - timedelta(days=7)).isoformat()
        rows = []
        for r in list_concept_mastery_rows():
            last_review = str(r.get("last_review_at") or "")[:10]
            if float(r.get("stability") or 0) > 0.5 and cutoff_old <= last_review <= cutoff_new:
                rows.append(r)
        rows.sort(key=lambda r: float(r.get("stability") or 0))
        for r in rows[:count]:
            review_items.append({
                "concept_tag": r["concept_tag"],
                "dimension": r["dimension"],
                "stability": r["stability"],
                "kind": "review",
            })
    except Exception as exc:
        print(f"[study_next] review-item build failed: {exc}")

    review_count = max(1, round(count * interleave_ratio))
    review_count = min(review_count, len(review_items))
    new_count = min(count - review_count, len(new_items))

    pool = new_items[:new_count] + review_items[:review_count]
    return pool


# ── Session context modifier ─────────────────────────────────────────────────


def session_modifier(base_weights: dict[str, float] | None = None) -> dict[str, float]:
    """Nudge dimension weights based on the last session's profile.

    - A long grammar session (>15 min, >80 % grammar) → halve grammar weight.
    - A quick session (<3 min) → slight universal boost (learner is fresh).
    - Tired/busy greeting → double vocabulary weight, halve grammar.
    """
    weights = dict(base_weights or dimension_weights())
    ctx = last_session_context()
    if not ctx:
        return weights

    dims = ctx.get("dimensions") or {}
    length = int(ctx.get("length_seconds") or 0)
    greeting = str(ctx.get("greeting_state") or "").strip().lower()

    # Long grammar-heavy session → lighten grammar next time.
    grammar_ratio = dims.get("grammar", 0)
    if length > 900 and grammar_ratio > 0.8:
        weights["grammar"] = max(0.01, weights.get("grammar", 0.1) * 0.5)

    # Tired / busy → vocabulary review, not grammar drills.
    if greeting in {"tired", "busy"}:
        weights["vocabulary"] = weights.get("vocabulary", 0.1) * 2.0
        weights["grammar"] = weights.get("grammar", 0.1) * 0.5

    # Quick session → small across-the-board boost (learner is fresh).
    if 0 < length < 180:
        for k in weights:
            weights[k] = weights.get(k, 0.1) * 1.1

    # Renormalise.
    total = sum(weights.values())
    if total > 0:
        weights = {k: round(v / total, 4) for k, v in weights.items()}
    return weights


# ── Reason objects ───────────────────────────────────────────────────────────


def build_reason(candidate: dict) -> dict:
    """Produce a structured reason so the frontend can show why a
    recommendation was chosen."""
    concept_tag = candidate.get("concept_tag") or ""
    title = candidate.get("title") or concept_tag
    dim = candidate.get("dimension") or "vocabulary"
    dim_label = dim.replace("_", " ").title()
    due = candidate.get("due", False)
    weak = candidate.get("weak", False)
    new_ = candidate.get("new", False)

    primary = "Start practicing."
    secondary = ""
    evidence: dict = {}

    if due:
        primary = f"“{title}” is due for review."
        evidence["due_since"] = candidate.get("next_review", "today")
    elif weak:
        primary = f"You struggled with “{title}” — practise it again."
        evidence["last_score"] = candidate.get("last_score")
    elif new_:
        primary = f"New concept: “{title}” — {dim_label.lower()} practice."
        evidence["dimension"] = dim
    else:
        primary = f"Keep working on “{title}” ({dim_label.lower()})."

    secondary = candidate.get("reason") or f"This helps build your {dim_label.lower()} skills."
    return {"primary": primary, "secondary": secondary, "evidence": evidence}


# ── Daily review cap ─────────────────────────────────────────────────────────


def capped_due_words(cap: int | None = None) -> tuple[list[dict], int]:
    """Return the daily due-word list with a soft cap.

    Returns ``(due_words, deferred_count)`` — the first `cap` items sorted by
    lowest retrievability (most urgent), and a count of how many were deferred
    to tomorrow.

    The cap is a soft limit — the learner can always choose "do more" after a
    session.
    """
    cap = cap if cap is not None else DAILY_REVIEW_CAP
    all_due = get_due_words()
    if len(all_due) <= cap:
        return all_due, 0

    # Sort by stability ascending (most likely forgotten first).
    all_due.sort(key=lambda w: float(w.get("stability") or 0))
    return all_due[:cap], len(all_due) - cap


def due_words_for_quick_session(limit: int = 8) -> list[dict]:
    """A small due-word set for the quick-pick low-floor session, honouring the
    daily cap."""
    capped, _ = capped_due_words()
    words = sorted(capped, key=lambda w: float(w.get("stability") or 0))
    return words[:limit]
