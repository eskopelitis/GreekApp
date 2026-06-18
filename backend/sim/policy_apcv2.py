"""Adaptive Progressive Controller v2 (APC-v2) Policy.
Combines Reference, Momentum, and Progressive approaches using adaptive slot allocation
and dimension-aware momentum/stall detection.
"""

from sim.policy_reference import ReferencePolicy, _DimStat
from sim.curriculum import Curriculum
from sim.policy import Item
import random

class APCv2Policy(ReferencePolicy):
    name = "apc-v2"

    def __init__(self, cur: Curriculum, gate_type: str = "A"):
        super().__init__(cur, gate_type)
        self.history_len = 20
        self.stalls_detected = 0

    def _s(self, concept: str, dim: str) -> _DimStat:
        st = super()._s(concept, dim)
        if not hasattr(st, 'recent_outcomes'):
            st.recent_outcomes = []
        if not hasattr(st, 'stalled'):
            st.stalled = False
        return st

    def observe(self, item: Item, score: float, correct: bool, t: float) -> None:
        super().observe(item, score, correct, t)
        st = self._s(item.concept, item.dimension)
        st.recent_outcomes.append(1 if correct else 0)
        if len(st.recent_outcomes) > self.history_len:
            st.recent_outcomes.pop(0)
            
        if len(st.recent_outcomes) >= 8:
            success_rate = sum(st.recent_outcomes) / len(st.recent_outcomes)
            if success_rate < 0.60 and not st.mastered:
                if not st.stalled:
                    self.stalls_detected += 1
                st.stalled = True
            elif success_rate > 0.75:
                st.stalled = False

    def _get_momentum(self, concept: str, dim: str) -> float:
        st = self._s(concept, dim)
        if not st.recent_outcomes:
            return 0.75
        return sum(st.recent_outcomes) / len(st.recent_outcomes)

    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = 10) -> list[Item]:
        target = self._current_target()
        
        momentums = [self._get_momentum(target.tag, d) for d in target.required_dims]
        avg_mom = sum(momentums) / len(momentums) if momentums else 0.75
        is_stalled = any(self._s(target.tag, d).stalled for d in target.required_dims)
        
        overdue_candidates = []
        for c in cur.concepts:
            for d in c.required_dims:
                st = self._s(c.tag, d)
                if st.attempts > 0 and t - st.last_served_t > 15 and not st.mastered:
                    overdue_candidates.append((c.tag, d))
        
        # Profile Classification
        if is_stalled:
            mode = "plateauer"
        elif len(overdue_candidates) > 10:
            mode = "forgetter"
        elif avg_mom > 0.85:
            mode = "fast"
        elif max(momentums) - min(momentums) > 0.35:
            mode = "asymmetric"
        elif avg_mom < 0.65:
            mode = "slow"
        else:
            mode = "normal"

        # Adaptive Budgets
        budget = {"warmup": 1, "review": 1, "core": 4, "contrast": 1, "stretch": 1, "production": 1}
        if mode == "fast":
            budget = {"warmup": 1, "review": 1, "core": 4, "contrast": 1, "stretch": 2, "production": 1}
        elif mode == "forgetter":
            budget = {"warmup": 1, "review": 3, "core": 3, "contrast": 1, "stretch": 1, "production": 1}
        elif mode == "asymmetric":
            budget = {"warmup": 1, "review": 1, "core": 5, "contrast": 1, "stretch": 0, "production": 2}
        elif mode == "slow":
            budget = {"warmup": 2, "review": 1, "core": 5, "contrast": 1, "stretch": 0, "production": 1}
        elif mode == "plateauer":
            budget = {"warmup": 2, "review": 1, "core": 4, "contrast": 1, "stretch": 0, "production": 1}

        items: list[Item] = []
        
        core_dims = [d for d in target.required_dims if not self._dim_mastered(target.tag, d)]
        if not core_dims: core_dims = list(target.required_dims)
        order = sorted(core_dims, key=lambda d: self._theta(target.tag, d))
        weakest = order[0]

        # 1. Warm-up / Scaffold
        for _ in range(budget["warmup"]):
            if mode == "plateauer":
                items.append(self._make(target, weakest, b=self._theta(target.tag, weakest) - 0.70))
            else:
                rev = self._oldest_practised()
                if rev:
                    c, d = rev
                    items.append(self._make(cur.get(c), d, b=self._theta(c, d) - 0.55))
                    self._s(c, d).last_served_t = t

        # 2. Review
        mastered = [c.tag for c in cur.concepts if self._concept_mastered(c.tag) and c.tag != target.tag]
        for _ in range(budget["review"]):
            if overdue_candidates:
                c_tag, d = random.choice(overdue_candidates)
                items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.25))
            elif mastered:
                c_tag = random.choice(mastered)
                d = random.choice(cur.get(c_tag).required_dims)
                items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.25))

        # 3. Contrast
        if mastered and budget["contrast"] > 0:
            c_tag = random.choice(mastered)
            d = random.choice(cur.get(c_tag).required_dims)
            items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.20))

        # 4. Stretch
        if budget["stretch"] > 0:
            for _ in range(budget["stretch"]):
                stretch_b = min(self._theta(target.tag, weakest) + 0.35, 0.95)
                items.append(self._make(target, weakest, b=stretch_b, prefer_production=True))

        # 5. Core & Production
        core_budget = max(0, lesson_size - len(items))
        for i in range(core_budget):
            prefer_prod = i < budget["production"]
            if mode in ["plateauer", "slow", "asymmetric"]:
                b = self._theta(target.tag, weakest) - 0.45
            else:
                b = self._theta(target.tag, weakest) - 0.28
                
            if i == core_budget - 1:
                b = max(target.base_difficulty, 0.75)
                prefer_prod = True
                
            items.append(self._make(target, weakest, b=b, prefer_production=prefer_prod))

        return items[:lesson_size]
