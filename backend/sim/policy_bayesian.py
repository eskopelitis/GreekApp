"""BayesianRouterPolicy — Inferred routing based on behavioral heuristics.

Tracks learner behavior over time and infers their latent profile.
Routes lesson selection by mixing the best inferred policy with a safe Reference fallback.
"""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Dict, List, Type

from sim.curriculum import Curriculum
from sim.policy import Policy, Item
from sim.policy_reference import ReferencePolicy
from sim.policy_tdp import TDPPolicy, TDPApcCarelessModePolicy, TDPPlateauPrereqDemotionPolicy, TDPForgetterModePolicy

META_PROFILES = [
    "fast",
    "careless",
    "slow",
    "plateauer",
    "asymmetric",
    "forgetter",
    "conversation_anxiety"
]

class BayesianRouterPolicy(Policy):
    name = "bayesian_router"

    def __init__(self, cur: Curriculum, gate_type: str = "A"):
        self.cur = cur
        self.gate_type = gate_type
        
        # Initialize sub-policies
        self.policies = {
            "reference": ReferencePolicy(cur, gate_type),
            "tdp": TDPPolicy(cur, gate_type),
            "tdp_careless": TDPApcCarelessModePolicy(cur, gate_type),
            "tdp_plateau": TDPPlateauPrereqDemotionPolicy(cur, gate_type),
            "tdp_forgetter": TDPForgetterModePolicy(cur, gate_type)
        }
        
        # Profile mapping to policy
        self.profile_to_policy = {
            "fast": "tdp",
            "careless": "tdp_careless",
            "slow": "reference",
            "plateauer": "tdp_plateau",
            "asymmetric": "reference", # Weak-dimension dense practice
            "forgetter": "tdp_forgetter", # Forgetter Mode
            "conversation_anxiety": "tdp_careless"
        }
        
        # Priors
        self.P_profile = {p: 1.0 / len(META_PROFILES) for p in META_PROFILES}
        
        # History for heuristics
        self.recent_successes = []
        self.recent_items = []
        
        self.total_sessions = 0
        self.last_inference_session = 0

    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = 10) -> list[Item]:
        self.total_sessions += 1
        
        if self.total_sessions - self.last_inference_session >= 10:
            self._update_inference()
            self.last_inference_session = self.total_sessions
            
        best_profile = max(self.P_profile.items(), key=lambda x: x[1])[0]
        best_policy_name = self.profile_to_policy[best_profile]
        
        primary = self.policies[best_policy_name]
        fallback = self.policies["reference"]
        
        lesson = []
        seen = set()

        def add_unique(candidates, target_size):
            for item in candidates:
                fp = item.fingerprint(cur)
                if fp not in seen:
                    lesson.append(item)
                    seen.add(fp)
                if len(lesson) == target_size:
                    break

        # Slots 1-7: Inferred primary policy
        target_primary = int(lesson_size * 0.70)
        attempts = 0
        while len(lesson) < target_primary and attempts < 3:
            candidates = primary.select_lesson(cur, t, lesson_size=10)
            add_unique(candidates, target_primary)
            attempts += 1

        # Slots 8-10: Reference fallback
        attempts = 0
        while len(lesson) < lesson_size and attempts < 5:
            needed = lesson_size - len(lesson)
            candidates = fallback.select_lesson(cur, t, lesson_size=needed + 5)
            add_unique(candidates, lesson_size)
            attempts += 1

        # If still short, force-fill with reference
        if len(lesson) < lesson_size:
            filler = fallback.select_lesson(cur, t, lesson_size=lesson_size)
            add_unique(filler, lesson_size)

        assert len(lesson) == lesson_size, f"BayesianRouter failed to select {lesson_size} unique items (got {len(lesson)})"
        return lesson

    def observe(self, item: Item, score: float, correct: bool, t: float) -> None:
        self.recent_successes.append(correct)
        self.recent_items.append((item, correct))
        
        # Keep window bounded to prevent memory issues, but enough for 10 sessions
        if len(self.recent_successes) > 100:
            self.recent_successes = self.recent_successes[-100:]
            self.recent_items = self.recent_items[-100:]
            
        # Propagate observation to ALL sub-policies to keep their state synchronized
        for pol in self.policies.values():
            pol.observe(item, score, correct, t)

    def _update_inference(self):
        # We need to map behavior heuristics to likelihood updates
        if not self.recent_successes:
            return
            
        success_rate = sum(self.recent_successes) / len(self.recent_successes)
        
        # Basic heuristic updates (very simplified for now)
        # fast: high success
        # careless: inconsistent, average success
        # slow: low success
        
        # We multiply priors by pseudo-likelihoods
        likelihoods = {p: 1.0 for p in META_PROFILES}
        
        if success_rate > 0.85:
            likelihoods["fast"] *= 1.5
            likelihoods["careless"] *= 0.8
            likelihoods["slow"] *= 0.5
        elif success_rate < 0.60:
            likelihoods["slow"] *= 1.5
            likelihoods["plateauer"] *= 1.3
            likelihoods["fast"] *= 0.5
        else:
            likelihoods["careless"] *= 1.2
            likelihoods["asymmetric"] *= 1.2
            
        # Normalize
        total = sum(self.P_profile[p] * likelihoods[p] for p in META_PROFILES)
        for p in META_PROFILES:
            self.P_profile[p] = (self.P_profile[p] * likelihoods[p]) / total

    @property
    def estimated_need(self):
        best_profile = max(self.P_profile.items(), key=lambda x: x[1])[0]
        return getattr(self.policies[self.profile_to_policy[best_profile]], "estimated_need", None)
    
    @property
    def _s(self):
        best_profile = max(self.P_profile.items(), key=lambda x: x[1])[0]
        return getattr(self.policies[self.profile_to_policy[best_profile]], "_s", None)
