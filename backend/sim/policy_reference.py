"""ReferencePolicy — the Adaptive Progression Engine, expressed as a pure in-sim
policy so its constants can be tuned against the harness *before* any of this is
wired into the live app.

It is the faithful prototype of the seven-component design:

  - **Ability estimate (G4)** — Elo-lite ``θ̂[concept,dim]`` updated from observed
    score vs the served difficulty (same logistic the learner uses). Drives ZPD
    difficulty targeting.
  - **Need-vector + path order (G3)** — march through the curriculum in
    dependency order, working the earliest not-yet-mastered concept whose
    prerequisites are mastered. ``estimated_need`` exposes the ranking for the
    diagnostic metric.
  - **ZPD targeting + overload (G4)** — core items at ``b = θ̂ − margin`` (success
    ≈ P*); an **assessment** item at the concept's level difficulty (proves
    mastery) and a **stretch** item above the ceiling (keeps difficulty rising).
  - **De-duplication (G2)** — every served item gets a *fresh* variant id, so an
    identical fingerprint never recurs across lessons (models on-demand surface
    regeneration). Concept *repetition* is allowed (review); duplicate
    *questions* are not.
  - **Spaced review** — warm-up slots re-test the longest-unseen practised
    dimension, refreshing the estimate and reinforcing memory.
  - **Anti-stall** — mastery is latched on *durable evidence* (see below), so a
    forgetter or a careless learner can never be knocked back below the gate by a
    decayed estimate or a noisy miss; and because θ̂ falls when items are missed,
    the ZPD target falls with it, scaffolding a struggling concept automatically.

**Mastery gate (the Phase-B refinement).** A dimension is "known" once the
learner has answered ``EVIDENCE_NEEDED`` items correctly *at or above the
concept's level difficulty* — i.e. demonstrated, durable skill, not a snapshot of
current estimated ability. This mirrors the live engine's FSRS-stability +
production-evidence gate and is what lets every learner profile lock in progress.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from sim.curriculum import Curriculum, PRODUCTION_TYPES
from sim.learner import K_DISCRIMINATION
from sim.policy import Item, Policy

# ── tunable constants (tuned against the harness in Phase B) ──────────────────
K_ELO = 0.30            # Elo step for the ability estimate
MASTERY_B = 0.75        # difficulty at which success demonstrates real mastery
                        # (≈ the learner's m≥0.80 bar; NOT the low teaching-entry
                        # difficulty — succeeding at an easy intro item proves
                        # nothing, so only items at/above here count as assessment)
MASTERY_RATE = 0.60     # required *recent success rate* at mastery difficulty.
                        # A rate (not a cumulative count) is essential: otherwise
                        # sheer persistence accumulates lucky correct answers and
                        # fakes mastery. Mirrors grading.grade_node's pass ratio.
MASTERY_WINDOW = 5      # how many recent at-level attempts the rate is taken over
MIN_ASSESS = 4          # minimum at-level attempts before mastery can be declared
STRETCH_CAP = 0.92      # ceiling on stretch difficulty (keeps it from wrecking θ̂)
LEVEL_EPS = 0.03        # tolerance band around MASTERY_B
ZPD_MARGIN = 0.28       # core difficulty offset below θ̂  → P ≈ P*
WARMUP_MARGIN = 0.55    # warm-up/review difficulty offset below θ̂ (easier)
STRETCH = 0.30          # stretch difficulty offset above θ̂ (overload)
N_WARMUP = 2            # warm-up / interleaved-review slots
N_ASSESS = 1            # item served at mastery difficulty (earns evidence)
N_STRETCH = 1


@dataclass
class _DimStat:
    theta: float = 0.0
    last_served_t: float = -1.0
    attempts: int = 0
    recent_assess: list[int] = field(default_factory=list)  # 1/0 at mastery difficulty
    mastered: bool = False

    # Gate B
    at_level_passes: int = 0
    last_at_level_pass_t: float = -1.0
    
    # Gate C
    prob_mastery: float = 0.01
    c2_mistake_penalty: int = 0
    
    # Gate D
    has_zpd_success: bool = False
    has_bridge_success: bool = False
    has_spaced_at_level: bool = False
    has_production: bool = False

    # Diagnostic & Router fields
    zpd_count: int = 0
    bridge_count: int = 0
    at_level_count: int = 0
    production_count: int = 0
    mistakes: int = 0
    recent_outcomes: list[int] = field(default_factory=list)

    # Gate F
    gate_f_passes: int = 0
    last_gate_f_pass_t: float = -1.0
    gate_f_mistake_penalty: int = 0

    # Gate G
    gate_g_zpd_successes: int = 0
    gate_g_zpd_attempts: int = 0
    gate_g_has_bridge: bool = False
    gate_g_has_at_level: bool = False
    gate_g_has_production: bool = False
    gate_g_last_success_t: float = -1.0
    
    # Gate G2
    gate_g2_zpd_successes: int = 0
    gate_g2_zpd_attempts: int = 0

    def assess_rate(self) -> float:
        return sum(self.recent_assess) / len(self.recent_assess) if self.recent_assess else 0.0


class ReferencePolicy(Policy):
    name = "reference"

    def __init__(self, cur: Curriculum, gate_type: str = "A"):
        self.cur = cur
        self.gate_type = gate_type
        self.stat: dict[tuple[str, str], _DimStat] = {}
        self._variant: dict[tuple[str, str, str], int] = {}  # fresh-variant counter
        self._type_cursor: dict[tuple[str, str], int] = {}

    # ── estimate accessors ────────────────────────────────────────────────────
    def _s(self, concept: str, dim: str) -> _DimStat:
        key = (concept, dim)
        st = self.stat.get(key)
        if st is None:
            st = _DimStat()
            self.stat[key] = st
        return st

    def _theta(self, concept: str, dim: str) -> float:
        return self._s(concept, dim).theta

    def _dim_mastered(self, concept: str, dim: str) -> bool:
        return self._s(concept, dim).mastered

    def _concept_mastered(self, concept: str) -> bool:
        c = self.cur.get(concept)
        return all(self._dim_mastered(concept, d) for d in c.required_dims)

    def _prereqs_met(self, concept: str) -> bool:
        c = self.cur.get(concept)
        return all(self._concept_mastered(p) for p in c.prereqs)

    # ── target selection (path order, prerequisite-gated) ─────────────────────
    def _current_target(self):
        for c in self.cur.concepts:
            if not self._concept_mastered(c.tag) and self._prereqs_met(c.tag):
                return c
        return self.cur.concepts[-1]   # everything mastered → keep polishing the last

    # ── item construction with fresh, never-duplicated variants ───────────────
    def _next_variant(self, concept: str, dim: str, ex_type: str) -> int:
        key = (concept, dim, ex_type)
        v = self._variant.get(key, 0)
        self._variant[key] = v + 1
        return v

    def _pick_type(self, concept, dim: str, prefer_production: bool) -> str:
        types = concept.items_for(dim)
        prod = [t for t in types if t in PRODUCTION_TYPES]
        if prefer_production and prod:
            return prod[0]
        key = (concept.tag, dim)
        i = self._type_cursor.get(key, 0)
        self._type_cursor[key] = i + 1
        return types[i % len(types)]

    def _make(self, concept, dim: str, b: float, prefer_production: bool = False) -> Item:
        ex_type = self._pick_type(concept, dim, prefer_production)
        return Item(
            concept=concept.tag, dimension=dim, ex_type=ex_type,
            b=round(max(-2.0, min(2.0, b)), 3),
            variant=self._next_variant(concept.tag, dim, ex_type),
        )

    # ── review selection (longest-unseen practised dimension) ─────────────────
    def _oldest_practised(self):
        """The dimension touched longest ago — interleaved review that also keeps
        in-progress earlier concepts consolidating (distributed practice)."""
        candidates = [(k, st) for k, st in self.stat.items() if st.attempts > 0]
        if not candidates:
            return None
        (concept, dim), _ = min(candidates, key=lambda kv: kv[1].last_served_t)
        return concept, dim

    # ── lesson composition ────────────────────────────────────────────────────
    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = 10) -> list[Item]:
        target = self._current_target()
        base = target.base_difficulty
        core_dims = [d for d in target.required_dims if not self._dim_mastered(target.tag, d)]
        if not core_dims:
            core_dims = list(target.required_dims)

        items: list[Item] = []

        # 1) warm-up / spaced review — refresh the longest-unseen practised dim.
        for _ in range(N_WARMUP):
            rev = self._oldest_practised()
            if rev is None:
                break
            c, d = rev
            items.append(self._make(cur.get(c), d, b=self._theta(c, d) - WARMUP_MARGIN))
            self._s(c, d).last_served_t = t   # mark so the next warm-up rotates

        # Need-vector within the concept: drive the *weakest* unmastered
        # dimension hardest (least evidence, then lowest θ̂). Production
        # dimensions (speaking/writing, no guessing) are the usual bottleneck, so
        # concentrating here is what unsticks slow/asymmetric learners.
        order = sorted(core_dims, key=lambda d: (self._s(target.tag, d).assess_rate(),
                                                 len(self._s(target.tag, d).recent_assess),
                                                 self._theta(target.tag, d)))
        weakest = order[0]
        second = order[1] if len(order) > 1 else order[0]

        # assessment + stretch slots are reserved; the rest is ZPD core.
        reserved = N_ASSESS + N_STRETCH
        core_budget = max(0, lesson_size - len(items) - reserved)
        for i in range(core_budget):
            dim = weakest if i % 3 != 2 else second   # ~⅔ on the bottleneck dim
            items.append(self._make(target, dim, b=self._theta(target.tag, dim) - ZPD_MARGIN,
                                    prefer_production=True))

        # assessment — at the *mastery* difficulty on the weakest dim. Passing
        # this is what earns durable mastery evidence (and only a genuinely strong
        # learner passes, so the path can't advance on shallow skill).
        assess_b = max(base, MASTERY_B)
        for _ in range(N_ASSESS):
            items.append(self._make(target, weakest, b=assess_b, prefer_production=True))

        # stretch — above the current ceiling (progressive overload), capped so a
        # too-hard probe doesn't drag the ability estimate down.
        for _ in range(N_STRETCH):
            stretch_b = min(self._theta(target.tag, weakest) + STRETCH, STRETCH_CAP)
            items.append(self._make(target, weakest, b=stretch_b, prefer_production=True))

        return items[:lesson_size]

    # ── feedback: Elo update + durable mastery evidence ───────────────────────
    def observe(self, item: Item, score: float, correct: bool, t: float) -> None:
        st = self._s(item.concept, item.dimension)
        expected = 1.0 / (1.0 + math.exp(-K_DISCRIMINATION * (st.theta - item.b)))
        st.theta = max(-1.5, min(1.6, st.theta + K_ELO * ((1.0 if correct else 0.0) - expected)))
        st.last_served_t = t
        st.attempts += 1
        
        # Categorize item for diagnostics and logic
        is_prod = getattr(item, "is_production", False) or item.ex_type in PRODUCTION_TYPES
        is_zpd = item.b <= st.theta - 0.15
        is_bridge = st.theta - 0.15 < item.b <= st.theta - 0.05
        is_at_level = item.b >= MASTERY_B - LEVEL_EPS
        
        if is_zpd: st.zpd_count += 1
        if is_bridge: st.bridge_count += 1
        if is_at_level: st.at_level_count += 1
        if is_prod: st.production_count += 1
        if not correct: st.mistakes += 1
        
        st.recent_outcomes.append(1 if correct else 0)
        if len(st.recent_outcomes) > 10:
            st.recent_outcomes.pop(0)
            
        # Durable mastery: gated by self.gate_type
        if not st.mastered:
            # Shared updates across all gates
            if is_zpd:
                st.gate_g_zpd_attempts += 1
                if correct: st.gate_g_zpd_successes += 1
                
            is_g2_zpd = st.theta - 0.30 <= item.b <= st.theta - 0.05
            if is_g2_zpd:
                st.gate_g2_zpd_attempts += 1
                if correct: st.gate_g2_zpd_successes += 1

            if correct and is_bridge:
                st.gate_g_has_bridge = True
                st.has_bridge_success = True
            if correct and is_at_level:
                st.gate_g_has_at_level = True
                st.has_spaced_at_level = True
                if st.last_at_level_pass_t < 0:
                    st.last_at_level_pass_t = t
                elif t >= st.last_at_level_pass_t + 1.0:
                    st.has_spaced_at_level = True # technically D needs it
            if correct and is_prod:
                st.gate_g_has_production = True
                st.has_production = True
            if correct:
                st.gate_g_last_success_t = t
                if is_zpd: st.has_zpd_success = True
            else:
                if is_at_level or is_bridge:
                    st.gate_f_mistake_penalty += 2

            if self.gate_type == "A":
                if is_at_level:
                    st.recent_assess.append(1 if correct else 0)
                    if len(st.recent_assess) > MASTERY_WINDOW:
                        st.recent_assess.pop(0)
                    if len(st.recent_assess) >= MIN_ASSESS and st.assess_rate() >= MASTERY_RATE:
                        st.mastered = True
            elif self.gate_type in ["B", "E"]:
                # Gate E is the same as Gate B (2 spaced passes)
                if is_at_level and correct:
                    if st.last_at_level_pass_t < 0:
                        st.at_level_passes = 1
                        st.last_at_level_pass_t = t
                    elif t >= st.last_at_level_pass_t + 1.0: # 1 session space
                        st.at_level_passes += 1
                        st.last_at_level_pass_t = t
                if st.at_level_passes >= 2:
                    st.mastered = True
            elif self.gate_type == "C":
                prior = st.prob_mastery
                if correct:
                    p_c_m = 0.90
                    p_c_nm = 0.20
                    likelihood = p_c_m * prior + p_c_nm * (1 - prior)
                    st.prob_mastery = (p_c_m * prior) / likelihood if likelihood > 0 else prior
                else:
                    p_m_m = 0.10
                    p_m_nm = 0.80
                    likelihood = p_m_m * prior + p_m_nm * (1 - prior)
                    st.prob_mastery = (p_m_m * prior) / likelihood if likelihood > 0 else prior
                if st.prob_mastery >= 0.90:
                    st.mastered = True
            elif self.gate_type == "C2":
                if not st.recent_outcomes:
                    base_success = 0.0
                else:
                    weights = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4]
                    w_out = list(zip(st.recent_outcomes, weights[-len(st.recent_outcomes):]))
                    base_success = sum(o * w for o, w in w_out) / sum(w for _, w in w_out)
                
                theta_conf = max(0.0, min(0.30, (st.theta - (MASTERY_B - 0.2)) * 0.5))
                spaced_bonus = 0.20 if st.has_spaced_at_level else 0.0
                prod_bonus = 0.10 if st.has_production else 0.0
                
                if not correct and (is_at_level or is_bridge):
                    st.c2_mistake_penalty = 1
                elif correct and st.c2_mistake_penalty > 0:
                    st.c2_mistake_penalty = 0
                    
                penalty = 0.30 * st.c2_mistake_penalty
                
                st.prob_mastery = (base_success * 0.60) + theta_conf + spaced_bonus + prod_bonus - penalty
                st.prob_mastery = max(0.0, min(1.0, st.prob_mastery))
                
                if st.prob_mastery >= 0.90:
                    st.mastered = True
            elif self.gate_type == "D":
                if st.has_zpd_success and st.has_bridge_success and st.has_spaced_at_level and st.has_production:
                    st.mastered = True
            elif self.gate_type == "F":
                # 3 total at-level passes, at least 2 sessions apart, no severe recent mistake
                if st.gate_f_mistake_penalty > 0 and correct:
                    st.gate_f_mistake_penalty = max(0, st.gate_f_mistake_penalty - 1)
                
                if is_at_level and correct:
                    if st.last_gate_f_pass_t < 0:
                        st.gate_f_passes = 1
                        st.last_gate_f_pass_t = t
                    elif t >= st.last_gate_f_pass_t + 2.0:
                        st.gate_f_passes += 1
                        st.last_gate_f_pass_t = t
                if st.gate_f_passes >= 3 and st.gate_f_mistake_penalty == 0:
                    st.mastered = True
            elif self.gate_type == "G":
                # ZPD success rate above threshold
                zpd_rate = st.gate_g_zpd_successes / max(1, st.gate_g_zpd_attempts)
                zpd_ok = zpd_rate > 0.70 and st.gate_g_zpd_attempts >= 3
                
                # retrievability proxy: last success was recently (within 5 sessions)
                ret_ok = (t - st.gate_g_last_success_t) <= 5.0
                
                if zpd_ok and st.gate_g_has_bridge and st.gate_g_has_at_level and st.gate_g_has_production and ret_ok:
                    st.mastered = True
            elif self.gate_type == "G2":
                zpd_rate = st.gate_g2_zpd_successes / max(1, st.gate_g2_zpd_attempts)
                zpd_ok = zpd_rate >= 0.70 and st.gate_g2_zpd_attempts >= 3
                
                ret_ok = (t - st.gate_g_last_success_t) <= 5.0
                
                concept_obj = self.cur.get(item.concept)
                has_prod_types = any(t in PRODUCTION_TYPES for t in concept_obj.items_for(item.dimension))
                prod_ok = st.gate_g_has_production if has_prod_types else True
                
                if zpd_ok and st.gate_g_has_bridge and st.gate_g_has_at_level and prod_ok and ret_ok:
                    st.mastered = True

    # ── diagnostic export (scored by metrics.diagnostic_prf) ──────────────────
    def estimated_need(self, cur: Curriculum) -> dict[str, float]:
        """Per-concept remaining need: how far each required dimension is from the
        recent at-level success-rate gate. Higher = needier."""
        need: dict[str, float] = {}
        for c in cur.concepts:
            gap = 0.0
            for d in c.required_dims:
                st = self._s(c.tag, d)
                if st.mastered:
                    continue
                sample_gap = max(0.0, (MIN_ASSESS - len(st.recent_assess)) / MIN_ASSESS)
                rate_gap = max(0.0, MASTERY_RATE - st.assess_rate()) / MASTERY_RATE
                gap += 0.5 * sample_gap + 0.5 * rate_gap
            need[c.tag] = gap / max(1, len(c.required_dims))
        return need
