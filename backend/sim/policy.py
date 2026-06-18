"""Selection policies driven head-to-head in the simulator.

A policy decides *which items to serve next*. It observes only what the real
engine could observe (item + score), never the learner's latent state.

Phase A ships two baselines:

  - ``FixedPolicy`` — a static syllabus: walk concept×dimension×type in a fixed
    order at the concept's nominal difficulty, always variant 0. Models "memorise
    a static deck" — it neither adapts difficulty nor avoids repeating identical
    questions, so it duplicates heavily and stalls when a learner finds a concept
    hard.
  - ``RandomPolicy`` — uniformly random concept/dimension/type/difficulty/variant.
    Spreads variants (few exact repeats) but wastes effort on locked or
    badly-targeted items.

The tuned ``ReferencePolicy`` (Elo + ZPD + need-vector + dedup + anti-stall) is
added in Phase B; it must beat both of these on every learner profile.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from sim.curriculum import Curriculum

LESSON_SIZE = 10


@dataclass
class Item:
    concept: str
    dimension: str
    ex_type: str
    b: float
    variant: int

    def fingerprint(self, cur: Curriculum) -> str:
        return cur.fingerprint(self.concept, self.dimension, self.ex_type, self.variant)


class Policy:
    """Base policy. Subclasses implement ``select_lesson``; ``observe`` is the
    feedback hook (no-op for non-adaptive baselines)."""

    name = "base"

    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = LESSON_SIZE) -> list[Item]:
        raise NotImplementedError

    def observe(self, item: Item, score: float, correct: bool, t: float) -> None:
        pass


def _triples(cur: Curriculum) -> list[tuple[str, str, str]]:
    """Every (concept, dimension, first-type) the curriculum can serve, in order."""
    out: list[tuple[str, str, str]] = []
    for c in cur.concepts:
        for d in c.required_dims:
            out.append((c.tag, d, c.items_for(d)[0]))
    return out


class FixedPolicy(Policy):
    name = "fixed"

    def __init__(self, cur: Curriculum):
        self._deck = _triples(cur)
        self._cursor = 0

    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = LESSON_SIZE) -> list[Item]:
        items: list[Item] = []
        for _ in range(lesson_size):
            concept, dim, ex_type = self._deck[self._cursor % len(self._deck)]
            self._cursor += 1
            items.append(Item(
                concept=concept, dimension=dim, ex_type=ex_type,
                b=cur.get(concept).base_difficulty, variant=0,  # always variant 0 → duplicates
            ))
        return items


class RandomPolicy(Policy):
    name = "random"

    def __init__(self, cur: Curriculum, seed: int = 0):
        self.rng = random.Random(seed)
        self._triples = _triples(cur)

    def select_lesson(self, cur: Curriculum, t: float, lesson_size: int = LESSON_SIZE) -> list[Item]:
        items: list[Item] = []
        for _ in range(lesson_size):
            concept = self.rng.choice(cur.concepts)
            dim = self.rng.choice(concept.required_dims)
            ex_type = self.rng.choice(concept.items_for(dim))
            items.append(Item(
                concept=concept.tag, dimension=dim, ex_type=ex_type,
                b=round(self.rng.random(), 3),
                variant=self.rng.randrange(0, 6),
            ))
        return items
