"""Phase B — reference adaptive policy properties.

These tests keep the prototype honest before any of the controller logic is
wired into the live app. They encode the Phase-B refinements found in the sim:

- mastery is a recent at-level success-rate gate, not a cumulative lucky-hit
  counter;
- generated items are fresh variants, so exact cross-lesson duplicates do not
  occur;
- the adaptive policy must beat fixed/random baselines on every synthetic
  learner profile.
"""

from __future__ import annotations

from sim import metrics
from sim.curriculum import build_curriculum
from sim.learner import PROFILES, SyntheticLearner
from sim.policy import FixedPolicy, RandomPolicy
from sim.policy_reference import (
    MASTERY_B,
    MASTERY_RATE,
    MASTERY_WINDOW,
    ReferencePolicy,
)
from sim.runner import run


def test_reference_policy_runs_for_every_profile_without_duplicates():
    for profile in PROFILES:
        res = run(lambda cur: ReferencePolicy(cur), profile, sessions=260, seed=0)
        assert res.frontier_monotonic
        assert res.max_drawdown == 0.0
        assert res.collisions == 0
        assert res.final_a1 if hasattr(res, "final_a1") else res.frontier_a1[-1] >= 0.0
        assert res.frontier_a1[-1] > 0.0


def test_reference_policy_beats_fixed_and_random_on_a1_progress():
    for profile in PROFILES:
        ref = run(lambda cur: ReferencePolicy(cur), profile, sessions=260, seed=0)
        fixed = run(lambda cur: FixedPolicy(cur), profile, sessions=260, seed=0)
        random = run(lambda cur: RandomPolicy(cur, seed=7), profile, sessions=260, seed=0)

        assert ref.collisions == 0
        assert fixed.collisions > 0
        assert random.collisions > 0
        assert ref.frontier_a1[-1] > fixed.frontier_a1[-1]
        assert ref.frontier_a1[-1] > random.frontier_a1[-1]


def test_reference_policy_reaches_a2_for_main_profiles():
    """The tuned policy clears A1 for representative normal/noisy profiles in a
    bounded budget; the deliberately slow profile is allowed to progress more
    slowly, but must still beat the baselines."""
    expected = {
        "fast": 220,
        "plateauer": 300,
        "forgetter": 260,
        "asymmetric": 260,
        "careless": 300,
    }
    for profile, budget in expected.items():
        res = run(lambda cur: ReferencePolicy(cur), profile, sessions=budget, seed=0)
        assert res.sessions_to_a2 is not None, (profile, res.summary())
        assert res.sessions_to_a2 <= budget

    slow = run(lambda cur: ReferencePolicy(cur), "slow", sessions=600, seed=0)
    assert slow.frontier_a1[-1] >= 0.5


def test_mastery_gate_is_recent_rate_not_lucky_cumulative_hits():
    """A few lucky correct answers at mastery difficulty must not advance a dim.

    The sim previously over-credited mastery by counting cumulative successes.
    This guard proves the refined gate requires a recent success rate over the
    assessment window, matching the app's server-side pass-ratio philosophy.
    """
    cur = build_curriculum()
    concept = cur.concepts_at("A1")[0]
    dim = concept.required_dims[0]
    policy = ReferencePolicy(cur)

    # Three correct answers exist, but the recent window is mostly misses.
    outcomes = [True, False, True, False, False, True, False]
    for t, correct in enumerate(outcomes):
        item = policy._make(concept, dim, b=MASTERY_B, prefer_production=False)
        policy.observe(item, score=100.0 if correct else 0.0, correct=correct, t=float(t))

    stat = policy._s(concept.tag, dim)
    assert sum(outcomes) >= 3
    assert len(stat.recent_assess) == min(MASTERY_WINDOW, len(outcomes))
    assert stat.assess_rate() < MASTERY_RATE
    assert not stat.mastered


def test_reference_diagnostic_tracks_true_need_better_than_random():
    cur = build_curriculum()
    ref_policy = ReferencePolicy(cur)
    learner = SyntheticLearner(cur, PROFILES["asymmetric"], seed=4)

    for session in range(160):
        t = float(session)
        for item in ref_policy.select_lesson(cur, t, 10):
            out = learner.answer(item.concept, item.dimension, item.ex_type, item.b, t)
            learner.learn(out, t)
            ref_policy.observe(item, out.score, out.correct, t)

    ref_prf = metrics.diagnostic_prf(ref_policy.estimated_need(cur), learner.true_need(160.0), k=10)
    assert ref_prf["precision"] >= 0.5
    assert ref_prf["recall"] >= 0.5
