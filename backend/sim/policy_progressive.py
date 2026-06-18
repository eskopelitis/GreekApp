"""ProgressivePolicy — implements a slot-based Progressive Mastery Controller.
Instead of a monolithic 'weakest skill' lesson, it mixes learning slots:
warm-up, due review, interleaved contrast, core weakness, production, and stretch.
"""

from sim.policy_reference import ReferencePolicy
from sim.curriculum import Curriculum
from sim.policy import Item
import random

class ProgressivePolicy(ReferencePolicy):
    name = "progressive"

    def __init__(self, cur: Curriculum, gate_type: str = "A"):
        super().__init__(cur, gate_type)

    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = 10) -> list[Item]:
        target = self._current_target()
        base = target.base_difficulty
        core_dims = [d for d in target.required_dims if not self._dim_mastered(target.tag, d)]
        if not core_dims:
            core_dims = list(target.required_dims)
            
        # Rank dimensions by weakness
        order = sorted(core_dims, key=lambda d: (self._s(target.tag, d).assess_rate(),
                                                 len(self._s(target.tag, d).recent_assess),
                                                 self._theta(target.tag, d)))
        weakest = order[0]

        items: list[Item] = []

        # 1. Warm-up retrieval (1-2 items)
        # Goal: ~90% success, build momentum. We use WARMUP_MARGIN (0.55 below theta)
        for _ in range(2):
            rev = self._oldest_practised()
            if rev is None:
                break
            c, d = rev
            items.append(self._make(cur.get(c), d, b=self._theta(c, d) - 0.55))
            self._s(c, d).last_served_t = t

        # 2. Due review (2 items)
        # Using oldest practised or random mastered concepts
        mastered = [c.tag for c in cur.concepts if self._concept_mastered(c.tag) and c.tag != target.tag]
        for _ in range(2):
            if mastered:
                c_tag = random.choice(mastered)
                d = random.choice(cur.get(c_tag).required_dims)
                items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.28))
            else:
                rev = self._oldest_practised()
                if rev:
                    c, d = rev
                    items.append(self._make(cur.get(c), d, b=self._theta(c, d) - 0.28))

        # 3. Interleaved contrast (1 item)
        # Nearby confusable concept to prevent brittle pattern matching
        if mastered:
            # simple proxy: just grab another mastered concept that is not target
            c_tag = random.choice(mastered)
            d = random.choice(cur.get(c_tag).required_dims)
            items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.28))

        # 4. Stretch (1 item)
        # Force progressive overload
        stretch_b = min(self._theta(target.tag, weakest) + 0.30, 0.92)
        items.append(self._make(target, weakest, b=stretch_b, prefer_production=True))

        # 5. Core weakness & Production (remaining items, usually 4)
        # Goal: ~75-85% success.
        core_budget = max(0, lesson_size - len(items))
        for i in range(core_budget):
            prefer_prod = (i < 2) # ensure production task slots
            b = self._theta(target.tag, weakest) - 0.28
            
            # The last core slot becomes the assessment item (mastery gate)
            if i == core_budget - 1:
                b = max(base, 0.75) # mastery difficulty threshold
                prefer_prod = True
                
            items.append(self._make(target, weakest, b=b, prefer_production=prefer_prod))

        # Ensure we don't exceed lesson size (though slots above sum to exactly 10)
        return items[:lesson_size]
