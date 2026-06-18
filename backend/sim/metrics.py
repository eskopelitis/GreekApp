"""Metrics that turn the four guarantees (G1–G4) into numbers.

  - **G1 progression** → Mastery Frontier ``F`` over time + monotonicity +
    sessions-to-A2.
  - **G2 dedup** → cross-lesson fingerprint collision count.
  - **G3 diagnostic** → precision/recall of the policy's weak-concept estimate
    against the learner's true need.
  - **G4 overload** → served-difficulty trend (should rise) + fraction of
    sessions with rolling success in the desirable band.

All functions are pure; the runner feeds them recorded series.
"""

from __future__ import annotations

from sim.curriculum import Curriculum
from sim.learner import SyntheticLearner


def frontier(learner: SyntheticLearner, cur: Curriculum, level: str | None = None) -> float:
    """Mean fraction of required dimensions mastered across concepts (in scope)."""
    concepts = cur.concepts_at(level) if level else cur.concepts
    if not concepts:
        return 0.0
    total = 0.0
    for c in concepts:
        mastered = sum(1 for d in c.required_dims if learner.is_dim_mastered(c.tag, d))
        total += mastered / max(1, len(c.required_dims))
    return total / len(concepts)


def rolling_mean(series: list[float], window: int = 10) -> list[float]:
    out: list[float] = []
    acc: list[float] = []
    for v in series:
        acc.append(v)
        if len(acc) > window:
            acc.pop(0)
        out.append(sum(acc) / len(acc))
    return out


def is_monotonic_nondecreasing(series: list[float], tol: float = 1e-6) -> bool:
    """True if the series never drops by more than ``tol`` (the Frontier is built
    from durable mastery ``m`` which never decreases, so this should hold exactly
    for any sane policy)."""
    return all(b >= a - tol for a, b in zip(series, series[1:]))


def max_drawdown(series: list[float]) -> float:
    """Largest single-step decrease (0.0 == never regressed)."""
    worst = 0.0
    for a, b in zip(series, series[1:]):
        worst = max(worst, a - b)
    return worst


def collision_count(served: list[tuple[int, str]]) -> int:
    """Number of items served whose exact fingerprint had already appeared in an
    *earlier, different* lesson. Deliberate same-lesson repeats are not counted."""
    first_lesson: dict[str, int] = {}
    collisions = 0
    for lesson_id, fp in served:
        seen = first_lesson.get(fp)
        if seen is not None and seen != lesson_id:
            collisions += 1
        else:
            first_lesson.setdefault(fp, lesson_id)
    return collisions


def sessions_to_threshold(frontier_series: list[float], threshold: float = 1.0) -> int | None:
    for i, f in enumerate(frontier_series):
        if f >= threshold - 1e-9:
            return i + 1
    return None


def difficulty_slope(mean_difficulty: list[float]) -> float:
    """Least-squares slope of served difficulty vs session index (>0 == rising)."""
    n = len(mean_difficulty)
    if n < 2:
        return 0.0
    xs = list(range(n))
    mx = sum(xs) / n
    my = sum(mean_difficulty) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, mean_difficulty))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den else 0.0


def fraction_in_band(success_series: list[float], lo: float = 0.65, hi: float = 0.88,
                     warmup: int = 5) -> float:
    """Fraction of (post-warmup) sessions whose rolling success rate sits in the
    desirable-difficulty band."""
    roll = rolling_mean(success_series, window=8)[warmup:]
    if not roll:
        return 0.0
    return sum(1 for v in roll if lo <= v <= hi) / len(roll)


def diagnostic_prf(estimated_need: dict[str, float], true_need: dict[str, float],
                   k: int = 10) -> dict[str, float]:
    """Precision/recall of the policy's top-k weak concepts vs the learner's true
    top-k neediest concepts."""
    if not estimated_need or not true_need:
        return {"precision": 0.0, "recall": 0.0}
    est_top = {c for c, _ in sorted(estimated_need.items(), key=lambda kv: -kv[1])[:k]}
    true_top = {c for c, _ in sorted(true_need.items(), key=lambda kv: -kv[1])[:k]}
    if not est_top:
        return {"precision": 0.0, "recall": 0.0}
    hit = len(est_top & true_top)
    return {
        "precision": hit / len(est_top),
        "recall": hit / len(true_top) if true_top else 0.0,
    }
