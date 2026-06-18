"""The simulation loop: drive a policy against a synthetic learner and record
the series the metrics consume.

One session == one simulated day (so memory decays between sessions). Each
session the policy picks a lesson; the learner answers each item at its current
effective ability, then learns from it; the policy observes only score+correct.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from sim import metrics
from sim.curriculum import Curriculum, build_curriculum
from sim.learner import PROFILES, LearnerProfile, SyntheticLearner
from sim.policy import LESSON_SIZE, Policy

PolicyFactory = Callable[[Curriculum], Policy]


@dataclass
class RunResult:
    profile: str
    policy: str
    seed: int
    frontier_all: list[float] = field(default_factory=list)
    frontier_a1: list[float] = field(default_factory=list)
    success_rate: list[float] = field(default_factory=list)
    mean_difficulty: list[float] = field(default_factory=list)
    mean_ability: list[float] = field(default_factory=list)
    served: list[tuple[int, str]] = field(default_factory=list)
    true_need: dict[str, float] = field(default_factory=dict)
    estimated_need: dict[str, float] = field(default_factory=dict)
    policy_stalls: int = 0
    stall_escape_rate: float = 0.0
    retest_pass_rate: float = 0.0
    
    # New metrics
    retention_stats: dict = field(default_factory=dict)
    transfer_accuracy: float = 0.0
    failure_type: str | None = None
    failure_diagnostics: dict = field(default_factory=dict)

    # ── derived metrics ──────────────────────────────────────────────────────
    @property
    def sessions_to_a2(self) -> int | None:
        return metrics.sessions_to_threshold(self.frontier_a1, threshold=1.0)

    @property
    def total_items_to_a2(self) -> int | None:
        s = self.sessions_to_a2
        return s * 10 if s else None

    @property
    def collisions(self) -> int:
        return metrics.collision_count(self.served)

    @property
    def difficulty_slope(self) -> float:
        return metrics.difficulty_slope(self.mean_difficulty)

    @property
    def fraction_in_band(self) -> float:
        return metrics.fraction_in_band(self.success_rate)

    @property
    def frontier_monotonic(self) -> bool:
        return metrics.is_monotonic_nondecreasing(self.frontier_all)

    @property
    def max_drawdown(self) -> float:
        return metrics.max_drawdown(self.frontier_all)

    @property
    def diagnostic(self) -> dict[str, float]:
        return metrics.diagnostic_prf(self.estimated_need, self.true_need)

    def summary(self) -> dict:
        return {
            "profile": self.profile,
            "policy": self.policy,
            "final_frontier": round(self.frontier_all[-1], 3) if self.frontier_all else 0.0,
            "final_a1": round(self.frontier_a1[-1], 3) if self.frontier_a1 else 0.0,
            "sessions_to_a2": self.sessions_to_a2,
            "items_to_a2": self.total_items_to_a2,
            "stalls": self.policy_stalls,
            "stall_escape": round(self.stall_escape_rate, 3),
            "retest_pass": round(self.retest_pass_rate, 3),
            "retention_7d": round(self.retention_stats.get("7d", {}).get("mean", 0), 3),
            "retention_60d": round(self.retention_stats.get("60d", {}).get("mean", 0), 3),
            "transfer_acc": round(self.transfer_accuracy, 3),
            "collisions": self.collisions,
            "difficulty_slope": round(self.difficulty_slope, 5),
            "fraction_in_band": round(self.fraction_in_band, 3),
            "monotonic": self.frontier_monotonic,
            "max_drawdown": round(self.max_drawdown, 4),
            "diagnostic": {k: round(v, 3) for k, v in self.diagnostic.items()},
        }


def run(policy_factory: PolicyFactory, profile: str | LearnerProfile,
        sessions: int = 300, seed: int = 0, lesson_size: int = LESSON_SIZE,
        curriculum: Curriculum | None = None) -> RunResult:
    cur = curriculum or build_curriculum()
    prof = profile if isinstance(profile, LearnerProfile) else PROFILES[profile]
    learner = SyntheticLearner(cur, prof, seed=seed)
    policy = policy_factory(cur)

    res = RunResult(profile=prof.name, policy=policy.name, seed=seed)

    for i in range(sessions):
        t = float(i)
        lesson = policy.select_lesson(cur, t, lesson_size)
        correct = 0
        bsum = 0.0
        asum = 0.0
        for item in lesson:
            theta = learner.effective_ability(item.concept, item.dimension, t)
            out = learner.answer(item.concept, item.dimension, item.ex_type, item.b, t)
            learner.learn(out, t)
            policy.observe(item, out.score, out.correct, t)
            res.served.append((i, item.fingerprint(cur)))
            correct += 1 if out.correct else 0
            bsum += item.b
            asum += theta
        n = max(1, len(lesson))
        res.success_rate.append(correct / n)
        res.mean_difficulty.append(bsum / n)
        res.mean_ability.append(asum / n)
        res.frontier_all.append(metrics.frontier(learner, cur))
        res.frontier_a1.append(metrics.frontier(learner, cur, level="A1"))
        if res.frontier_a1[-1] >= 1.0 - 1e-9:
            break

    # -- Post-run metrics --
    
    # 1. Delayed Retention
    t_stop = float(i)
    def measure_retention(t_eval: float):
        total, prod_total, forgotten = 0.0, 0.0, 0
        n, n_prod = 0, 0
        for c in cur.concepts_at("A1"):
            for d in c.required_dims:
                theta = learner.effective_ability(c.tag, d, t_eval)
                total += theta
                n += 1
                if d in ["speaking", "writing", "pronunciation"]:
                    prod_total += theta
                    n_prod += 1
                if theta < 0.40:
                    forgotten += 1
        return {"mean": total / max(1, n), "prod": prod_total / max(1, n_prod), "forgotten": forgotten}
        
    res.retention_stats["7d"] = measure_retention(t_stop + 7.0)
    res.retention_stats["21d"] = measure_retention(t_stop + 21.0)
    res.retention_stats["60d"] = measure_retention(t_stop + 60.0)
    
    # 2. Transfer Test
    transfer_correct = 0
    transfer_total = 0
    for c in cur.concepts_at("A1"):
        for d in c.required_dims:
            # A transfer item is essentially harder by ~0.35 because it's novel
            b_transfer = c.base_difficulty + 0.35
            types = c.items_for(d)
            for ty in types:
                out = learner.answer(c.tag, d, ty, b_transfer, t_stop)
                if out.correct: transfer_correct += 1
                transfer_total += 1
    res.transfer_accuracy = transfer_correct / max(1, transfer_total)

    # 3. Quality Gate (Transfer and Retention Thresholds)
    # Default tuned thresholds
    req_ret = 0.90
    req_trans = 0.65
    
    # Profile-specific overrides
    if prof.name in ["careless", "careless_forgetter"]:
        req_trans = 0.60
    elif prof.name == "conversation_anxiety":
        req_trans = 0.58
    elif prof.name in ["slow", "plateauer", "plateauer_careless", "slow_forgetter", "slow_asymmetric", "gamma_chi_pronunciation_plateau", "grammar_case_plateau"]:
        req_ret = 0.88
        req_trans = 0.60
    
    if res.sessions_to_a2 is not None:
        if res.retention_stats["60d"]["mean"] < req_ret:
            res.failure_type = "retention_fail"
            res.frontier_a1 = [] 
            res.failure_diagnostics = {"reason": f"ret_60d={res.retention_stats['60d']['mean']:.2f} < {req_ret}"}
        elif res.transfer_accuracy < req_trans:
            res.failure_type = "transfer_fail"
            res.frontier_a1 = []
            res.failure_diagnostics = {"reason": f"trans={res.transfer_accuracy:.2f} < {req_trans}"}

    # 4. Failure Diagnostics
    if res.sessions_to_a2 is None and not res.failure_type:
        # Determine why it timed out (did it stall, was the gate too strict, or was it just slow?)
        # Check if the policy thought it was completely done:
        policy_finished = True
        for c in cur.concepts_at("A1"):
            for d in c.required_dims:
                st = getattr(policy, "_s", lambda c,d: None)(c.tag, d)
                if st and not getattr(st, "mastered", False):
                    policy_finished = False
                    break
                    
        max_latent = max(res.frontier_a1) if res.frontier_a1 else 0.0
        
        if policy_finished:
            res.failure_type = "progression_fail"  # Policy prematurely stopped
        elif max_latent >= 0.95:
            res.failure_type = "evidence_fail"     # Policy gate too strict despite high latent ability
        else:
            res.failure_type = "timeout_fail"      # Policy was too slow or learner plateaued
            
        unmastered = []
        for c in cur.concepts_at("A1"):
            for d in c.required_dims:
                st = getattr(policy, "_s", lambda c,d: None)(c.tag, d)
                if st and not getattr(st, "mastered", False):
                    unmastered.append({
                        "concept": c.tag,
                        "dim": d,
                        "theta": learner._cell(c.tag, d).m,
                        "attempts": getattr(st, "attempts", 0),
                        "zpd_count": getattr(st, "zpd_count", 0),
                        "bridge_count": getattr(st, "bridge_count", 0),
                        "at_level_count": getattr(st, "at_level_count", 0),
                        "production_count": getattr(st, "production_count", 0),
                        "mistakes": getattr(st, "mistakes", 0),
                        "last_10_outcomes": getattr(st, "recent_outcomes", [])
                    })
        res.failure_diagnostics = {"unmastered": unmastered}
    res.policy_stalls = getattr(policy, "stalls_detected", 0)
    
    # APC-v3 specific metrics
    evs = getattr(policy, "stall_events", [])
    if evs:
        res.stall_escape_rate = sum(1 for e in evs if e["escaped"]) / len(evs)
    rt_att = getattr(policy, "retest_attempts", 0)
    if rt_att > 0:
        res.retest_pass_rate = getattr(policy, "retest_passes", 0) / rt_att
        
    est = getattr(policy, "estimated_need", None)
    if callable(est):
        try:
            res.estimated_need = est(cur)
        except Exception:
            res.estimated_need = {}
    return res
