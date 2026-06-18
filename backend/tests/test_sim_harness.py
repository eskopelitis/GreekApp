"""Phase A — simulation harness self-tests.

These assert the harness itself is sound (curriculum well-formed, learner model
behaves, metrics correct) and characterise the baselines, so later phases can
assert the real controller *beats* them. They do NOT touch the app DB or API.
"""

from __future__ import annotations

import pytest

from sim import metrics
from sim.curriculum import DIMENSIONS, build_curriculum
from sim.learner import PROFILES, P_STAR, SyntheticLearner
from sim.policy import FixedPolicy, RandomPolicy
from sim.runner import run


# ── curriculum ────────────────────────────────────────────────────────────────
def test_curriculum_is_well_formed():
    cur = build_curriculum()
    # 6+5+7 units × 4 concepts.
    assert len(cur.concepts) == (6 + 5 + 7) * 4
    tags = {c.tag for c in cur.concepts}
    for c in cur.concepts:
        # prerequisites must reference real concepts
        for p in c.prereqs:
            assert p in tags
        # required dimensions are canonical
        assert all(d in DIMENSIONS for d in c.required_dims)
    # A1 has no external prereqs on its very first concept
    a1 = cur.concepts_at("A1")
    assert a1[0].prereqs == ()


def test_downstream_count_rewards_early_concepts():
    cur = build_curriculum()
    first = cur.concepts_at("A1")[0]
    last = cur.concepts_at("B1")[-1]
    # The very first concept gates ~everything; the last gates nothing.
    assert cur.downstream_count(first.tag) > cur.downstream_count(last.tag)
    assert cur.downstream_count(last.tag) == 0


# ── learner model ──────────────────────────────────────────────────────────────
def test_practice_raises_mastery_and_is_monotonic():
    cur = build_curriculum()
    learner = SyntheticLearner(cur, PROFILES["fast"], seed=1)
    c = cur.concepts_at("A1")[0]
    dim = c.required_dims[0]
    last = -1.0
    for t in range(40):
        out = learner.answer(c.tag, dim, c.items_for(dim)[0], b=c.base_difficulty, t=float(t))
        learner.learn(out, float(t))
        m = learner._cell(c.tag, dim).m
        assert m >= last - 1e-9      # durable mastery never drops
        last = m
    assert learner.is_dim_mastered(c.tag, dim)


def test_forgetting_reduces_retrievability_over_time():
    cur = build_curriculum()
    learner = SyntheticLearner(cur, PROFILES["forgetter"], seed=2)
    c = cur.concepts_at("A1")[0]
    dim = c.required_dims[0]
    for t in range(5):
        learner.learn(learner.answer(c.tag, dim, "choose_meaning", 0.2, float(t)), float(t))
    r_now = learner.retrievability(c.tag, dim, 5.0)
    r_later = learner.retrievability(c.tag, dim, 60.0)
    assert r_later < r_now


def test_desirable_difficulty_band_learns_fastest():
    """Learning gain is maximised when the success probability is near P* —
    items that are far too easy or far too hard teach little. We scan difficulty
    and assert the *peak-gain* item is the one whose P sits closest to P*."""
    cur = build_curriculum()
    c = cur.concepts_at("A1")[0]
    dim = c.required_dims[0]

    def gain_and_p(b: float) -> tuple[float, float]:
        learner = SyntheticLearner(cur, PROFILES["slow"], seed=3)
        before = learner._cell(c.tag, dim).m
        out = learner.answer(c.tag, dim, "choose_meaning", b, 0.0)  # df uses out.p_true (deterministic)
        learner.learn(out, 0.0)
        return learner._cell(c.tag, dim).m - before, out.p_true

    grid = [round(x * 0.25, 3) for x in range(-12, 13)]   # b ∈ [-3, 3]
    results = [(b, *gain_and_p(b)) for b in grid]
    best_b, best_gain, best_p = max(results, key=lambda r: r[1])
    assert abs(best_p - P_STAR) < 0.1     # peak learning happens in the ZPD
    # And the peak beats both extremes.
    assert best_gain > gain_and_p(-3.0)[0]   # trivially easy
    assert best_gain > gain_and_p(3.0)[0]    # impossibly hard


# ── metrics ─────────────────────────────────────────────────────────────────────
def test_collision_count_counts_only_cross_lesson_repeats():
    served = [(0, "x"), (0, "x"), (1, "x"), (1, "y"), (2, "y")]
    # "x": first lesson 0 (same-lesson repeat ignored), reused in lesson 1 → +1.
    # "y": first lesson 1, reused in lesson 2 → +1.
    assert metrics.collision_count(served) == 2


def test_monotonic_and_drawdown_helpers():
    assert metrics.is_monotonic_nondecreasing([0.1, 0.1, 0.2, 0.3])
    assert not metrics.is_monotonic_nondecreasing([0.3, 0.2])
    assert metrics.max_drawdown([0.3, 0.2, 0.25]) == pytest.approx(0.1)


def test_difficulty_slope_sign():
    assert metrics.difficulty_slope([0.1, 0.2, 0.3, 0.4]) > 0
    assert metrics.difficulty_slope([0.4, 0.3, 0.2, 0.1]) < 0


def test_diagnostic_prf_perfect_and_disjoint():
    true = {f"c{i}": float(10 - i) for i in range(10)}  # c0 neediest
    perfect = metrics.diagnostic_prf(true, true, k=3)
    assert perfect["precision"] == 1.0 and perfect["recall"] == 1.0
    flipped = {f"c{i}": float(i) for i in range(10)}     # reverse ranking
    disjoint = metrics.diagnostic_prf(flipped, true, k=3)
    assert disjoint["precision"] < 1.0


# ── baselines run end-to-end ─────────────────────────────────────────────────────
def test_baselines_run_and_produce_series():
    for factory in (lambda cur: FixedPolicy(cur), lambda cur: RandomPolicy(cur, seed=5)):
        res = run(factory, "fast", sessions=60, seed=0)
        assert len(res.frontier_all) == 60
        assert res.frontier_monotonic                 # G1: never regresses
        assert 0.0 <= res.frontier_all[-1] <= 1.0


def test_fixed_policy_duplicates_heavily():
    """The static deck always serves variant 0 → it re-serves identical questions
    across lessons (the failure the dedup layer must fix)."""
    res = run(lambda cur: FixedPolicy(cur), "fast", sessions=60, seed=0)
    assert res.collisions > 0


def test_random_policy_barely_progresses():
    """Sanity on the baseline: undirected random practice should make little
    headway on A1 — this is exactly the floor the adaptive policy must beat."""
    res = run(lambda cur: RandomPolicy(cur, seed=1), "fast", sessions=200, seed=0)
    assert res.frontier_a1[-1] < 0.5


def test_fast_learner_outlearns_slow_with_targeted_practice():
    """Profile effect, isolated from policy: identical well-targeted drilling
    makes the fast learner master a concept-dimension faster than the slow one."""
    cur = build_curriculum()
    c = cur.concepts_at("A1")[0]
    dim = c.required_dims[0]

    def drill(profile: str) -> float:
        learner = SyntheticLearner(cur, PROFILES[profile], seed=1)
        for t in range(30):
            out = learner.answer(c.tag, dim, "choose_meaning", 0.0, float(t))
            learner.learn(out, float(t))
        return learner._cell(c.tag, dim).m

    fast_m, slow_m = drill("fast"), drill("slow")
    assert fast_m > slow_m > 0.0
