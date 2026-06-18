"""Adaptive Progressive Controller v3 (APC-v3) Policy.
Implements Scaffold -> Bridge -> Retest ladder, hard at-level evidence floors,
and Reference burst mode for stubborn stalls.
"""

from sim.policy_reference import ReferencePolicy, _DimStat
from sim.curriculum import Curriculum
from sim.policy import Item
import random

class APCv3Policy(ReferencePolicy):
    name = "apc-v3"

    def __init__(self, cur: Curriculum, gate_type: str = "A"):
        super().__init__(cur, gate_type)
        self.history_len = 20
        self.stalls_detected = 0
        
        # New tracking for APC-v3 metrics
        self.retest_attempts = 0
        self.retest_passes = 0
        self.stall_events = [] # list of (session_t, concept, dim, mastered_by_t)

    def _s(self, concept: str, dim: str) -> _DimStat:
        st = super()._s(concept, dim)
        if not hasattr(st, 'recent_outcomes'):
            st.recent_outcomes = []
        if not hasattr(st, 'stalled'):
            st.stalled = False
        if not hasattr(st, 'consecutive_stalls'):
            st.consecutive_stalls = 0
        if not hasattr(st, 'stall_session'):
            st.stall_session = -1
        return st

    def observe(self, item: Item, score: float, correct: bool, t: float) -> None:
        super().observe(item, score, correct, t)
        st = self._s(item.concept, item.dimension)
        st.recent_outcomes.append(1 if correct else 0)
        if len(st.recent_outcomes) > self.history_len:
            st.recent_outcomes.pop(0)
            
        # Track retest passes for metric
        if getattr(item, 'is_retest', False):
            self.retest_attempts += 1
            if correct:
                self.retest_passes += 1
            
        if len(st.recent_outcomes) >= 8:
            success_rate = sum(st.recent_outcomes) / len(st.recent_outcomes)
            if success_rate < 0.60 and not st.mastered:
                if not st.stalled:
                    self.stalls_detected += 1
                    st.stall_session = t
                    self.stall_events.append({"t": t, "c": item.concept, "d": item.dimension, "escaped": False})
                st.stalled = True
                st.consecutive_stalls += 1
            elif success_rate > 0.75:
                st.stalled = False
                st.consecutive_stalls = 0
                
        # Check for stall escapes
        for ev in self.stall_events:
            if not ev["escaped"] and t <= ev["t"] + 3:
                if self._s(ev["c"], ev["d"]).mastered:
                    ev["escaped"] = True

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
        
        core_dims = [d for d in target.required_dims if not self._dim_mastered(target.tag, d)]
        if not core_dims: core_dims = list(target.required_dims)
        
        order = sorted(core_dims, key=lambda d: self._theta(target.tag, d))
        weakest = order[0]
        
        st_weak = self._s(target.tag, weakest)
        
        overdue_candidates = []
        for c in cur.concepts:
            for d in c.required_dims:
                st = self._s(c.tag, d)
                if st.attempts > 0 and t - st.last_served_t > 15 and not st.mastered:
                    overdue_candidates.append((c.tag, d))
        
        mode = "normal"
        if st_weak.consecutive_stalls >= 30: # arbitrary threshold for "repeated_stall_without_gain"
            mode = "burst"
        elif is_stalled:
            mode = "plateauer"
        elif len(overdue_candidates) > 10:
            mode = "forgetter"
        elif avg_mom > 0.85:
            mode = "fast"
        elif max(momentums) - min(momentums) > 0.35:
            mode = "asymmetric"
        elif avg_mom < 0.65:
            mode = "careless" if sum([self._s(target.tag, d).attempts for d in core_dims]) > 15 else "slow"

        items: list[Item] = []
        
        # Helper function to easily make items and tag them
        def make_it(b, prod, tag=""):
            it = self._make(target, weakest, b=b, prefer_production=prod)
            if tag == "retest":
                it.is_retest = True
            items.append(it)
            
        def add_review(count):
            mastered = [c.tag for c in cur.concepts if self._concept_mastered(c.tag) and c.tag != target.tag]
            for _ in range(count):
                if overdue_candidates:
                    c_tag, d = random.choice(overdue_candidates)
                    items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.25))
                elif mastered:
                    c_tag = random.choice(mastered)
                    d = random.choice(cur.get(c_tag).required_dims)
                    items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.25))
                else:
                    rev = self._oldest_practised()
                    if rev:
                        c, d = rev
                        items.append(self._make(cur.get(c), d, b=self._theta(c, d) - 0.25))
                        
        def add_contrast(count):
            mastered = [c.tag for c in cur.concepts if self._concept_mastered(c.tag) and c.tag != target.tag]
            for _ in range(count):
                if mastered:
                    c_tag = random.choice(mastered)
                    d = random.choice(cur.get(c_tag).required_dims)
                    items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.20))
                    
        def add_warmup(count):
            for _ in range(count):
                rev = self._oldest_practised()
                if rev:
                    c, d = rev
                    items.append(self._make(cur.get(c), d, b=self._theta(c, d) - 0.55))

        base_diff = target.base_difficulty
        theta = self._theta(target.tag, weakest)

        if mode == "fast":
            add_warmup(1)
            add_review(1)
            for _ in range(4): make_it(theta - 0.28, False)
            for _ in range(2): make_it(min(theta + 0.35, 0.95), True)
            make_it(max(base_diff, 0.75), True) # production
            add_contrast(1)
            
        elif mode == "forgetter":
            add_warmup(1)
            add_review(3)
            for _ in range(3): make_it(theta - 0.28, False)
            make_it(max(base_diff, 0.75), False, "retest") # bridge/retest
            make_it(max(base_diff, 0.75), True, "retest") # production
            add_contrast(1)
            
        elif mode == "slow":
            add_warmup(2)
            for _ in range(4): make_it(theta - 0.28, False)
            make_it(max(base_diff, 0.75), False) # core 5
            make_it(max(base_diff, 0.75), False, "retest")
            make_it(max(base_diff, 0.75), True, "retest") # production
            add_review(1)
            
        elif mode == "plateauer":
            make_it(max(base_diff, theta), False) # diagnostic
            for _ in range(2): make_it(theta - 0.70, False) # scaffold
            for _ in range(2): make_it(theta - 0.35, False) # bridge
            for _ in range(2): make_it(max(base_diff, 0.75), False, "retest") # at-level retest
            make_it(max(base_diff, 0.75), True, "retest") # production
            add_review(1)
            make_it(theta - 0.50, False) # confidence close
            
        elif mode == "asymmetric":
            # strong maintenance
            strongest = sorted(target.required_dims, key=lambda d: self._theta(target.tag, d))[-1]
            items.append(self._make(target, strongest, b=self._theta(target.tag, strongest) - 0.10))
            add_review(1)
            for _ in range(5): make_it(theta - 0.28, False) # weak core
            for _ in range(2): make_it(max(base_diff, 0.75), True, "retest") # weak prod/retest
            add_contrast(1)
            
        elif mode == "careless":
            make_it(max(base_diff, theta), False) # diagnostic
            for _ in range(4): make_it(theta - 0.28, False)
            add_contrast(2)
            make_it(max(base_diff, 0.75), True, "retest") # production
            add_review(1)
            make_it(min(theta + 0.35, 0.95), False) # stretch
            
        elif mode == "burst":
            # Reference Burst
            for _ in range(6): make_it(max(base_diff, 0.75), False, "retest") # at-level core
            for _ in range(2): make_it(theta - 0.50, False) # scaffold/bridge
            make_it(max(base_diff, 0.75), True, "retest") # production
            add_review(1)
            
        else:
            # Fallback
            for _ in range(8): make_it(theta - 0.28, False)
            make_it(max(base_diff, 0.75), True, "retest")
            add_review(1)

        return items[:10]
