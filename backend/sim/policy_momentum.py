"""MomentumPolicy — an enhancement over ReferencePolicy that dynamically scales
the Zone of Proximal Development (ZPD) based on recent learner momentum.

How it works:
Instead of a fixed ZPD_MARGIN and fixed STRETCH size, this policy monitors
the learner's success rate over the last N items (global momentum).
- High momentum (> 0.85): The learner is cruising. We shrink the ZPD margin 
  (making core items harder and pushing their estimated ability faster) and 
  increase the stretch difficulty.
- Low momentum (< 0.50): The learner is struggling. We widen the ZPD margin 
  (giving easier items to rebuild confidence) and reduce stretch difficulty 
  to prevent frustration and estimate crashing.
"""

from sim.policy_reference import ReferencePolicy
from sim.curriculum import Curriculum
from sim.policy import Item

MOMENTUM_WINDOW = 15

class MomentumPolicy(ReferencePolicy):
    name = "momentum"

    def __init__(self, cur: Curriculum, gate_type: str = "A"):
        super().__init__(cur, gate_type)
        self.recent_history = []

    def observe(self, item: Item, score: float, correct: bool, t: float) -> None:
        super().observe(item, score, correct, t)
        
        self.recent_history.append(1 if correct else 0)
        if len(self.recent_history) > MOMENTUM_WINDOW:
            self.recent_history.pop(0)

    def _get_momentum(self) -> float:
        if not self.recent_history:
            return 0.75  # default/starting assumption
        return sum(self.recent_history) / len(self.recent_history)

    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = 10) -> list[Item]:
        # Temporarily adjust the constants based on momentum before calling the parent logic
        momentum = self._get_momentum()
        
        import sim.policy_reference as pr
        
        # Save original values
        orig_zpd = pr.ZPD_MARGIN
        orig_stretch = pr.STRETCH
        
        try:
            if momentum > 0.85:
                # Cruising: harder core items, bigger stretch
                pr.ZPD_MARGIN = 0.10
                pr.STRETCH = 0.45
            elif momentum < 0.60:
                # Struggling: easier core items, smaller stretch
                pr.ZPD_MARGIN = 0.45
                pr.STRETCH = 0.15
            else:
                # Normal
                pr.ZPD_MARGIN = 0.28
                pr.STRETCH = 0.30

            items = super().select_lesson(cur, t, lesson_size)
            return items
        finally:
            # Restore original values
            pr.ZPD_MARGIN = orig_zpd
            pr.STRETCH = orig_stretch
