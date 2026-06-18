"""Synthetic learners for the simulation harness.

Each learner carries a *true latent* per-(concept,dimension) memory cell that the
selection policy never sees directly — it must infer ability from observed
outcomes, exactly like the real engine infers it from `curriculum_attempts`.

Model (all on a [0,1] latent scale, shared with concept difficulty):

  - **mastery** ``m`` — durable skill, grows with practice (diminishing returns).
  - **stability** ``S`` (days) — memory strength; spaced, well-targeted practice
    grows it. Drives forgetting.
  - **retrievability** ``R = exp(-Δt / S)`` — how much of ``m`` is accessible now.
  - **effective ability** ``θ_eff = m · R``.
  - **answering** ``P(correct) = guess + (1−guess−slip)·σ(k·(θ_eff − b))``.
  - **learning** is maximised in the *zone of proximal development*: the gain is
    scaled by a desirable-difficulty factor ``df = exp(−((P − p*) / s)²)`` so
    items that are too easy *or* too hard teach little. This is the mechanism
    that makes a ZPD-targeting policy out-learn fixed/random baselines.

Prerequisites gate learning: practising a concept whose prerequisites are not yet
mastered yields heavily damped gains (you cannot really learn U2 before U1).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from sim.curriculum import Curriculum, PRODUCTION_TYPES

MASTERY_M = 0.80          # per-dimension mastery threshold
K_DISCRIMINATION = 5.0    # logistic steepness
P_STAR = 0.80             # ideal success probability for learning
DD_SIGMA = 0.22           # width of the desirable-difficulty window
S_INIT = 1.0              # initial stability (days)
S_BASE_GAIN = 0.20        # additive stability floor per practice
STAB_GAIN = 0.60          # multiplicative stability growth (× df)
LOCKED_LEARN_DAMP = 0.15  # learning multiplier when prerequisites unmet

_CHOICE_GUESS = 0.20      # ~recognition floor
_PRODUCTION_GUESS = 0.0


@dataclass
class LearnerProfile:
    name: str
    learn_rate: float = 0.25
    slip: float = 0.05
    stab_gain: float = STAB_GAIN
    decay_scale: float = 1.0                # >1 = forgets faster (S grows slower)
    dim_scale: dict[str, float] = field(default_factory=dict)  # per-dim learn multiplier


PROFILES: dict[str, LearnerProfile] = {
    "fast":       LearnerProfile("fast", learn_rate=0.36, slip=0.03),
    "slow":       LearnerProfile("slow", learn_rate=0.13, slip=0.05),
    "plateauer":  LearnerProfile("plateauer", learn_rate=0.11, slip=0.06, stab_gain=0.35),
    "forgetter":  LearnerProfile("forgetter", learn_rate=0.26, slip=0.05,
                                 stab_gain=0.25, decay_scale=2.2),
    "asymmetric": LearnerProfile("asymmetric", learn_rate=0.27, slip=0.05,
                                 dim_scale={"speaking": 0.4, "listening": 0.55,
                                            "pronunciation": 0.5}),
    "careless":   LearnerProfile("careless", learn_rate=0.26, slip=0.20),
    "slow_forgetter": LearnerProfile("slow_forgetter", learn_rate=0.13, slip=0.05, stab_gain=0.25, decay_scale=2.2),
    "careless_forgetter": LearnerProfile("careless_forgetter", learn_rate=0.26, slip=0.20, stab_gain=0.25, decay_scale=2.2),
    "asymmetric_forgetter": LearnerProfile("asymmetric_forgetter", learn_rate=0.27, slip=0.05, stab_gain=0.25, decay_scale=2.2, dim_scale={"speaking": 0.4, "listening": 0.55, "pronunciation": 0.5}),
    "slow_asymmetric": LearnerProfile("slow_asymmetric", learn_rate=0.13, slip=0.05, dim_scale={"speaking": 0.4, "listening": 0.55, "pronunciation": 0.5}),
    "plateauer_careless": LearnerProfile("plateauer_careless", learn_rate=0.11, slip=0.20, stab_gain=0.35),
    "pronunciation-only-weak": LearnerProfile("pronunciation-only-weak", learn_rate=0.27, slip=0.05, dim_scale={"pronunciation": 0.2}),
    "grammar-only-weak": LearnerProfile("grammar-only-weak", learn_rate=0.27, slip=0.05, dim_scale={"grammar": 0.2}),
    
    # Greek-specific hard profiles
    "gamma_chi_pronunciation_plateau": LearnerProfile("gamma_chi_pronunciation_plateau", learn_rate=0.15, slip=0.08, stab_gain=0.30, dim_scale={"pronunciation": 0.15}),
    "high_reading_low_speaking": LearnerProfile("high_reading_low_speaking", learn_rate=0.27, slip=0.05, dim_scale={"reading": 1.5, "speaking": 0.15}),
    "grammar_case_plateau": LearnerProfile("grammar_case_plateau", learn_rate=0.18, slip=0.06, stab_gain=0.30, dim_scale={"grammar": 0.2}),
    "listening_good_speaking_bad": LearnerProfile("listening_good_speaking_bad", learn_rate=0.25, slip=0.05, dim_scale={"listening": 1.4, "speaking": 0.25}),
    "conversation_anxiety": LearnerProfile("conversation_anxiety", learn_rate=0.25, slip=0.25, dim_scale={"speaking": 0.6}),
    "forgetter_with_pronunciation_weakness": LearnerProfile("forgetter_with_pronunciation_weakness", learn_rate=0.26, slip=0.05, stab_gain=0.25, decay_scale=2.2, dim_scale={"pronunciation": 0.3}),
}


@dataclass
class Cell:
    m: float = 0.0
    S: float = S_INIT
    last_t: float = 0.0
    practices: int = 0
    production_practices: int = 0


@dataclass
class Outcome:
    concept: str
    dimension: str
    ex_type: str
    b: float
    correct: bool
    score: float       # 100 / 0 — what a policy / the ledger observes
    p_true: float      # the latent P(correct) — harness-internal only
    is_production: bool


class SyntheticLearner:
    def __init__(self, curriculum: Curriculum, profile: LearnerProfile, seed: int = 0):
        self.cur = curriculum
        self.profile = profile
        self.rng = random.Random(seed)
        self.cells: dict[tuple[str, str], Cell] = {}

    # ── state helpers ────────────────────────────────────────────────────────
    def _cell(self, concept: str, dim: str) -> Cell:
        key = (concept, dim)
        cell = self.cells.get(key)
        if cell is None:
            cell = Cell()
            self.cells[key] = cell
        return cell

    def retrievability(self, concept: str, dim: str, t: float) -> float:
        cell = self._cell(concept, dim)
        if cell.practices == 0:
            return 0.0
        return math.exp(-max(0.0, t - cell.last_t) / max(0.05, cell.S))

    def effective_ability(self, concept: str, dim: str, t: float) -> float:
        return self._cell(concept, dim).m * self.retrievability(concept, dim, t)

    def is_dim_mastered(self, concept: str, dim: str) -> bool:
        return self._cell(concept, dim).m >= MASTERY_M

    def is_concept_mastered(self, concept: str) -> bool:
        c = self.cur.get(concept)
        return all(self.is_dim_mastered(concept, d) for d in c.required_dims)

    def prereqs_met(self, concept: str) -> bool:
        c = self.cur.get(concept)
        return all(self.is_concept_mastered(p) for p in c.prereqs)

    # ── interaction ──────────────────────────────────────────────────────────
    def _guess(self, ex_type: str) -> float:
        return _PRODUCTION_GUESS if ex_type in PRODUCTION_TYPES else _CHOICE_GUESS

    def p_correct(self, concept: str, dim: str, ex_type: str, b: float, t: float) -> float:
        theta = self.effective_ability(concept, dim, t)
        guess = self._guess(ex_type)
        slip = self.profile.slip
        core = 1.0 / (1.0 + math.exp(-K_DISCRIMINATION * (theta - b)))
        return guess + (1.0 - guess - slip) * core

    def answer(self, concept: str, dim: str, ex_type: str, b: float, t: float) -> Outcome:
        p = self.p_correct(concept, dim, ex_type, b, t)
        correct = self.rng.random() < p
        return Outcome(
            concept=concept, dimension=dim, ex_type=ex_type, b=b,
            correct=correct, score=100.0 if correct else 0.0, p_true=p,
            is_production=ex_type in PRODUCTION_TYPES,
        )

    def learn(self, out: Outcome, t: float) -> None:
        """Apply a learning update for one answered item."""
        cell = self._cell(out.concept, out.dimension)
        # Desirable-difficulty factor: peak learning near P_STAR.
        df = math.exp(-((out.p_true - P_STAR) / DD_SIGMA) ** 2)
        rate = self.profile.learn_rate * self.profile.dim_scale.get(out.dimension, 1.0)
        if not self.prereqs_met(out.concept):
            rate *= LOCKED_LEARN_DAMP
        gain = rate * df * (1.0 - cell.m)
        cell.m = min(1.0, cell.m + gain)
        # Stability grows with spaced, in-band practice; forgetters grow it slower.
        cell.S = (cell.S * (1.0 + self.profile.stab_gain * df) + S_BASE_GAIN) / self.profile.decay_scale
        cell.last_t = t
        cell.practices += 1
        if out.is_production:
            cell.production_practices += 1

    # ── diagnostics (true-state, for metric scoring only) ────────────────────
    def true_need(self, t: float) -> dict[str, float]:
        """Per-concept 'how much does this learner truly still need to learn',
        used only to score the policy's diagnostic accuracy."""
        need: dict[str, float] = {}
        for c in self.cur.concepts:
            gap = 0.0
            for d in c.required_dims:
                gap += (1.0 - self._cell(c.tag, d).m)
            need[c.tag] = gap / max(1, len(c.required_dims))
        return need
