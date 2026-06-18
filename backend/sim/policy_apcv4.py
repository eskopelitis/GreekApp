"""Adaptive Progressive Controller v4 (APC-v4) Policy.
Hybrid APC-v3 + Reference Rescue.
Detects if the learner's stall escape rate is too low, and switches from
diluted scaffolding to a brute-force Reference Rescue mode to force mastery accumulation.
"""

from sim.policy_apcv3 import APCv3Policy
from sim.curriculum import Curriculum
from sim.policy import Item
import random

class APCv4Policy(APCv3Policy):
    name = "apc-v4"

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
                    
        # Calculate local stall escape rate for the weakest dimension
        local_stalls = sum(1 for e in self.stall_events if e["c"] == target.tag and e["d"] == weakest)
        local_escapes = sum(1 for e in self.stall_events if e["c"] == target.tag and e["d"] == weakest and e["escaped"])
        local_escape_rate = local_escapes / local_stalls if local_stalls > 0 else 1.0

        mode = "normal"
        if is_stalled:
            # If stall escape rate is bad after 2 stalls, or we've stalled 3+ times in a row
            if (local_stalls >= 2 and local_escape_rate < 0.40) or st_weak.consecutive_stalls >= 3:
                # Determine specific rescue mode
                if avg_mom < 0.50: # Plateauer signature (low momentum everywhere despite effort)
                    mode = "plateauer_rescue"
                else:
                    mode = "reference_rescue"
            else:
                mode = "plateauer" # normal APC-v3 plateauer
        elif len(overdue_candidates) > 10:
            mode = "forgetter"
        elif avg_mom > 0.85:
            mode = "fast"
        elif max(momentums) - min(momentums) > 0.35:
            mode = "asymmetric"
        elif avg_mom < 0.65:
            mode = "careless" if sum([self._s(target.tag, d).attempts for d in core_dims]) > 15 else "slow"

        items: list[Item] = []
        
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
            make_it(max(base_diff, 0.75), True)
            add_contrast(1)
            
        elif mode == "forgetter":
            add_warmup(1)
            add_review(3)
            for _ in range(3): make_it(theta - 0.28, False)
            make_it(max(base_diff, 0.75), False, "retest")
            make_it(max(base_diff, 0.75), True, "retest")
            add_contrast(1)
            
        elif mode == "slow":
            add_warmup(2)
            for _ in range(4): make_it(theta - 0.28, False)
            make_it(max(base_diff, 0.75), False)
            make_it(max(base_diff, 0.75), False, "retest")
            make_it(max(base_diff, 0.75), True, "retest")
            add_review(1)
            
        elif mode == "plateauer":
            make_it(max(base_diff, theta), False)
            for _ in range(2): make_it(theta - 0.70, False)
            for _ in range(2): make_it(theta - 0.35, False)
            for _ in range(2): make_it(max(base_diff, 0.75), False, "retest")
            make_it(max(base_diff, 0.75), True, "retest")
            add_review(1)
            make_it(theta - 0.50, False)
            
        elif mode == "asymmetric":
            strongest = sorted(target.required_dims, key=lambda d: self._theta(target.tag, d))[-1]
            items.append(self._make(target, strongest, b=self._theta(target.tag, strongest) - 0.10))
            add_review(1)
            for _ in range(5): make_it(theta - 0.28, False)
            for _ in range(2): make_it(max(base_diff, 0.75), True, "retest")
            add_contrast(1)
            
        elif mode == "careless":
            make_it(max(base_diff, theta), False)
            for _ in range(4): make_it(theta - 0.28, False)
            add_contrast(2)
            make_it(max(base_diff, 0.75), True, "retest")
            add_review(1)
            make_it(min(theta + 0.35, 0.95), False)
            
        elif mode == "reference_rescue":
            for _ in range(6): make_it(max(base_diff, 0.75), False, "retest")
            make_it(theta - 0.70, False) # scaffold
            make_it(theta - 0.35, False) # bridge
            make_it(max(base_diff, 0.75), True, "retest") # production
            add_review(1) # review/contrast

        elif mode == "plateauer_rescue":
            make_it(max(base_diff, theta), False) # diagnostic
            for _ in range(2): make_it(theta - 0.70, False) # scaffold
            for _ in range(5): make_it(max(base_diff, 0.75), False, "retest") # at-level
            make_it(max(base_diff, 0.75), True, "retest") # production
            make_it(theta - 0.50, False) # confidence close
            
        else:
            for _ in range(8): make_it(theta - 0.28, False)
            make_it(max(base_diff, 0.75), True, "retest")
            add_review(1)

        return items[:10]
