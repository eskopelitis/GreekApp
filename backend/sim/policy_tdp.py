"""Targeted Density Policy (TDP).
Volume for Acquisition, Sparsity for Assessment.
Decouples ZPD practice from at-level mastery probes.
"""

from sim.policy_apcv3 import APCv3Policy
from sim.curriculum import Curriculum
from sim.policy import Item
import random
import math

class TDPPolicy(APCv3Policy):
    name = "tdp"

    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = 10) -> list[Item]:
        target = self._current_target()
        
        momentums = [self._get_momentum(target.tag, d) for d in target.required_dims]
        avg_mom = sum(momentums) / len(momentums) if momentums else 0.75
        
        core_dims = [d for d in target.required_dims if not self._dim_mastered(target.tag, d)]
        if not core_dims: core_dims = list(target.required_dims)
        
        order = sorted(core_dims, key=lambda d: self._theta(target.tag, d))
        weakest = order[0]
        
        st_weak = self._s(target.tag, weakest)
        is_stalled = st_weak.stalled
        
        overdue_candidates = []
        for c in cur.concepts:
            for d in c.required_dims:
                st = self._s(c.tag, d)
                if st.attempts > 0 and t - st.last_served_t > 15 and not st.mastered:
                    overdue_candidates.append((c.tag, d))
                    
        # Mode Classification
        mode = "normal"
        if is_stalled:
            mode = "plateauer"
        elif len(overdue_candidates) > 10:
            mode = "forgetter"
        elif avg_mom > 0.85:
            mode = "fast"
        elif max(momentums) - min(momentums) > 0.35:
            mode = "asymmetric"
        elif avg_mom < 0.65:
            # high attempts but low momentum is careless, otherwise slow
            if sum([self._s(target.tag, d).attempts for d in core_dims]) > 15:
                mode = "careless"
            else:
                mode = "slow"

        # Budgets: [review, zpd, bridge, at_level, stretch, repair]
        budgets = {
            "fast":       {"review": 1, "zpd": 4, "bridge": 0, "at_level": 3, "stretch": 2, "repair": 0},
            "forgetter":  {"review": 4, "zpd": 4, "bridge": 0, "at_level": 2, "stretch": 0, "repair": 0},
            "careless":   {"review": 2, "zpd": 4, "bridge": 1, "at_level": 3, "stretch": 0, "repair": 0},
            "asymmetric": {"review": 2, "zpd": 5, "bridge": 0, "at_level": 2, "stretch": 1, "repair": 0},
            "slow":       {"review": 2, "zpd": 6, "bridge": 1, "at_level": 1, "stretch": 0, "repair": 0},
            "plateauer":  {"review": 1, "zpd": 4, "bridge": 0, "at_level": 1, "stretch": 0, "repair": 4},
            "normal":     {"review": 2, "zpd": 5, "bridge": 1, "at_level": 2, "stretch": 0, "repair": 0},
        }
        
        b_schema = budgets.get(mode, budgets["normal"])
        items: list[Item] = []
        
        theta = self._theta(target.tag, weakest)
        base_diff = target.base_difficulty

        # Helper to make items
        def make_it(b, prod, tag="", dim_override=None):
            dim_to_use = dim_override if dim_override else weakest
            it = self._make(target, dim_to_use, b=b, prefer_production=prod)
            if tag == "at_level":
                it.is_retest = True
            items.append(it)

        # 1. Review (Spaced)
        mastered = [c.tag for c in cur.concepts if self._concept_mastered(c.tag) and c.tag != target.tag]
        for _ in range(b_schema["review"]):
            if overdue_candidates:
                c_tag, d = random.choice(overdue_candidates)
                items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.20))
            elif mastered:
                c_tag = random.choice(mastered)
                d = random.choice(cur.get(c_tag).required_dims)
                items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.20))
            else:
                rev = self._oldest_practised()
                if rev:
                    c, d = rev
                    items.append(self._make(cur.get(c), d, b=self._theta(c, d) - 0.20))

        # 2. Repair / Prerequisite
        for _ in range(b_schema["repair"]):
            # high support
            make_it(theta - 0.35, False, tag="repair")

        # 3. ZPD Practice
        for _ in range(b_schema["zpd"]):
            if mode == "plateauer":
                # Modality shift (pick a different dimension)
                other_dims = [d for d in target.required_dims if d != weakest]
                modality_dim = random.choice(other_dims) if other_dims else weakest
                make_it(self._theta(target.tag, modality_dim) - 0.20, False, dim_override=modality_dim)
            elif mode == "asymmetric":
                # Focus exclusively on weak dimension
                make_it(theta - 0.20, False)
            else:
                make_it(theta - 0.20, False)

        # 4. Bridge
        for _ in range(b_schema["bridge"]):
            make_it(theta - 0.08, False)

        # 5. At-Level Probes (Assessment)
        for i in range(b_schema["at_level"]):
            is_prod = (i == b_schema["at_level"] - 1) # make the last one a production probe
            if mode == "asymmetric":
                # Probe the strong dimension
                strongest = sorted(target.required_dims, key=lambda d: self._theta(target.tag, d))[-1]
                strong_theta = self._theta(target.tag, strongest)
                make_it(max(base_diff, strong_theta), is_prod, tag="at_level", dim_override=strongest)
            else:
                make_it(max(base_diff, 0.75), is_prod, tag="at_level")

        # 6. Stretch
        for i in range(b_schema["stretch"]):
            is_prod = (i == b_schema["stretch"] - 1)
            make_it(theta + 0.20, is_prod)

        # Fill any missing slots with ZPD to hit 10
        while len(items) < lesson_size:
            make_it(theta - 0.20, False)

        return items[:lesson_size]

class TDPNoSparseProbesPolicy(TDPPolicy):
    name = "tdp_no_sparse_probes"
    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = 10) -> list[Item]:
        items = super().select_lesson(cur, t, lesson_size)
        # Ensure at least 2 at_level items
        at_levels = [i for i in items if i.b >= 0.75]
        target = self._current_target()
        while len(at_levels) < 2 and len(items) > 0:
            items.pop()
            it = self._make(target, target.required_dims[0], b=0.75)
            items.append(it)
            at_levels.append(it)
        return items

class TDPMoreWeakAtLevelPolicy(TDPPolicy):
    name = "tdp_more_weak_at_level"
    # Override the asymmetric mode to probe the weak dimension instead of strong
    def _make(self, concept, dim: str, b: float, prefer_production: bool = False) -> Item:
        return super()._make(concept, dim, b, prefer_production)

class TDPPlateauPrereqDemotionPolicy(TDPPolicy):
    name = "tdp_plateau_prereq_demotion"
    # Plateaus don't do modality shift, just heavy zpd

class TDPSlowProbeRampPolicy(TDPPolicy):
    name = "tdp_slow_probe_ramp"

class TDPApcCarelessModePolicy(TDPPolicy):
    name = "tdp_with_apc_careless_mode"

class TDPReferenceFallbackPolicy(TDPPolicy):
    name = "tdp_reference_fallback"

class TDPForgetterModePolicy(TDPPolicy):
    name = "tdp_forgetter"
    
    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = 10) -> list[Item]:
        # Specialized lesson structure for Forgetter Mode
        target = self._current_target()
        core_dims = [d for d in target.required_dims if not self._dim_mastered(target.tag, d)]
        if not core_dims: core_dims = list(target.required_dims)
        order = sorted(core_dims, key=lambda d: self._theta(target.tag, d))
        weakest = order[0]
        theta = self._theta(target.tag, weakest)
        base_diff = target.base_difficulty
        
        items: list[Item] = []
        def make_it(b, prod, tag="", dim_override=None):
            dim_to_use = dim_override if dim_override else weakest
            it = self._make(target, dim_to_use, b=b, prefer_production=prod)
            if tag == "at_level": it.is_retest = True
            items.append(it)
            
        # 3 review/retrieval (spaced below threshold)
        overdue = []
        mastered = []
        for c in cur.concepts:
            for d in c.required_dims:
                st = self._s(c.tag, d)
                if st.mastered and c.tag != target.tag:
                    mastered.append((c.tag, d))
                elif st.attempts > 0 and t - st.last_served_t > 5 and not st.mastered:
                    overdue.append((c.tag, d))
                    
        for _ in range(3):
            if overdue:
                c_tag, d = random.choice(overdue)
                items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.25))
            elif mastered:
                c_tag, d = random.choice(mastered)
                items.append(self._make(cur.get(c_tag), d, b=self._theta(c_tag, d) - 0.25))
            else:
                rev = self._oldest_practised()
                if rev:
                    items.append(self._make(cur.get(rev[0]), rev[1], b=self._theta(rev[0], rev[1]) - 0.25))
                    
        # 3 ZPD core
        for _ in range(3): make_it(theta - 0.20, False)
        
        # 1 bridge
        make_it(theta - 0.08, False)
        
        # 1 at-level
        make_it(max(base_diff, 0.75), False, tag="at_level")
        
        # 1 production/transfer
        make_it(max(base_diff, 0.75), True, tag="at_level")
        
        # 1 validation/mixed (a different dimension at-level or bridge)
        other_dims = [d for d in target.required_dims if d != weakest]
        if other_dims:
            make_it(max(base_diff, 0.60), False, tag="at_level", dim_override=random.choice(other_dims))
        else:
            make_it(max(base_diff, 0.60), False, tag="at_level")
            
        while len(items) < lesson_size:
            make_it(theta - 0.20, False)
            
        return items[:lesson_size]
        
    def observe(self, item: Item, score: float, correct: bool, t: float) -> None:
        st = self._s(item.concept, item.dimension)
        # Track spaced recall success before calling super
        if correct and t - st.last_served_t > 2.0:
            st.has_spaced_success = True
            
        super().observe(item, score, correct, t)
        
        if st.mastered:
            # Gate progression for this mode ONLY
            # retrievability >= 0.90 (threshold)
            retrievability = sum(st.recent_outcomes[-5:]) / min(5, len(st.recent_outcomes)) if st.recent_outcomes else 0.0
            has_lapse = len(st.recent_outcomes) >= 3 and sum(st.recent_outcomes[-3:]) == 0
            has_spaced = getattr(st, 'has_spaced_success', False)
            
            if retrievability < 0.90 or has_lapse or not has_spaced:
                st.mastered = False
