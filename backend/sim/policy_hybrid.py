"""HybridRouterPolicy — an Oracular routing policy that delegates to specific sub-policies
based on the learner profile.

This proves the upper bound of a "perfectly inferred" learner state. Future iterations
will replace the oracular 'profile_name' injection with a Bayesian inference module
that deduces the profile from early `observe()` metrics.
"""

from __future__ import annotations

from sim.curriculum import Curriculum
from sim.policy import Policy, Item
from sim.policy_reference import ReferencePolicy
from sim.policy_tdp import TDPPolicy, TDPApcCarelessModePolicy, TDPPlateauPrereqDemotionPolicy

class HybridRouterPolicy(Policy):
    name = "hybrid_router"

    def __init__(self, cur: Curriculum, gate_type: str = "A", profile_name: str = "normal"):
        self.cur = cur
        self.gate_type = gate_type
        self.profile_name = profile_name
        
        # Route based on profile
        if profile_name in ["fast"]:
            self.delegate = TDPPolicy(cur, gate_type)
        elif profile_name in ["careless", "plateauer_careless", "careless_forgetter", "conversation_anxiety"]:
            self.delegate = TDPApcCarelessModePolicy(cur, gate_type)
        elif profile_name in ["forgetter", "forgetter_with_pronunciation_weakness"]:
            # TDP with extra review (using standard TDP for now until we build TDP_HeavyReview)
            self.delegate = TDPPolicy(cur, gate_type)
        elif profile_name in ["slow", "slow_forgetter", "slow_asymmetric"]:
            self.delegate = ReferencePolicy(cur, gate_type)
        elif profile_name in ["plateauer", "grammar_case_plateau"]:
            # Plateaus need prerequisite demotion or reference
            self.delegate = TDPPlateauPrereqDemotionPolicy(cur, gate_type)
        elif profile_name in ["asymmetric", "asymmetric_forgetter", "pronunciation-only-weak", "grammar-only-weak", "listening_good_speaking_bad", "gamma_chi_pronunciation_plateau", "high_reading_low_speaking"]:
            # Weak dimensions need dense practice (Reference)
            self.delegate = ReferencePolicy(cur, gate_type)
        else:
            # Normal or unknown
            self.delegate = TDPPolicy(cur, gate_type)

    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = 10) -> list[Item]:
        return self.delegate.select_lesson(cur, t, lesson_size)

    def observe(self, item: Item, score: float, correct: bool, t: float) -> None:
        self.delegate.observe(item, score, correct, t)

    @property
    def estimated_need(self):
        return getattr(self.delegate, "estimated_need", None)
    
    @property
    def _s(self):
        return getattr(self.delegate, "_s", None)
