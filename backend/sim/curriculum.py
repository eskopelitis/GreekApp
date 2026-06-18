"""Synthetic A1→B1 curriculum graph for the simulation harness.

This mirrors the *structure* of the real Learn Path (see
``Specs/GreekΦωνή — A1 Learn Path Seed.md`` and the A1→B1 coverage map) without
depending on any app module:

  - 3 levels (A1: 6 units, A2: 5 units, B1: 7 units),
  - 4 concepts per unit modelled on the real node kinds
    (vocabulary / grammar / pronunciation / conversation),
  - each concept declares the **mastery dimensions** it requires (mirroring
    ``pipeline/exercise_types.MASTERY_DIMENSION``),
  - prerequisite edges form a chain within a unit and gate unit→unit and
    level→level transitions (the checkpoint gate),
  - each concept has a base difficulty on the same [0,1] latent scale the
    learner ability lives on, ramping by level + unit.

Items (individual questions) are addressed by a stable *fingerprint*
``concept|dimension|type|variant`` so the harness can measure cross-lesson
duplication exactly the way the real ``pipeline/dedup`` layer will.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Canonical mastery dimensions — mirrors study_next.DEFAULT_DIMENSIONS.
DIMENSIONS = [
    "vocabulary", "grammar", "pronunciation",
    "listening", "reading", "speaking", "writing",
]

LEVELS = ["A1", "A2", "B1"]
UNITS_PER_LEVEL = {"A1": 6, "A2": 5, "B1": 7}
LEVEL_BASE_DIFFICULTY = {"A1": 0.30, "A2": 0.52, "B1": 0.72}

# Concept "kind" → required mastery dimensions (mirrors the real node types and
# the exercise_types dimension routing). Production-bearing kinds require
# speaking/writing so the "can recognise, can't produce" gap is modelled.
KIND_DIMENSIONS = {
    "vocabulary":   ["vocabulary", "listening"],
    "grammar":      ["grammar", "reading"],
    "pronunciation": ["pronunciation", "speaking"],
    "conversation": ["speaking", "listening", "grammar"],
}

# Dimension → plausible exercise types (mirrors exercise_types.MASTERY_DIMENSION
# inverted). Used to generate item variants and to model production vs recognition.
DIMENSION_TYPES = {
    "vocabulary": ["choose_meaning", "match_pairs", "picture_choice"],
    "grammar": ["fill_blank", "dialogue_cloze"],
    "pronunciation": ["speak", "repeat", "shadow"],
    "listening": ["listening_comprehension", "dictation"],
    "reading": ["comprehension"],
    "speaking": ["speak"],
    "writing": ["dictation"],
}

# Types that count as *production* (vs recognition) — drives the shallowness
# diagnostic and the production-gate.
PRODUCTION_TYPES = {"speak", "repeat", "shadow", "dictation"}

# How many distinct surface variants exist per (concept, dimension, type).
# A dedup-aware policy can repeat a concept this many times before it is forced
# to reuse a fingerprint (and even then only when a repeat is review-justified).
VARIANTS_PER_ITEM = 6

KINDS = ["vocabulary", "grammar", "pronunciation", "conversation"]


@dataclass(frozen=True)
class Concept:
    tag: str
    level: str
    unit: str
    kind: str
    required_dims: tuple[str, ...]
    prereqs: tuple[str, ...]
    base_difficulty: float

    def items_for(self, dimension: str) -> list[str]:
        """Exercise types available for one of this concept's dimensions."""
        return DIMENSION_TYPES.get(dimension, ["choose_meaning"])


@dataclass
class Curriculum:
    concepts: list[Concept] = field(default_factory=list)

    def __post_init__(self) -> None:
        self._by_tag = {c.tag: c for c in self.concepts}
        # Precompute downstream count (how many concepts list this one,
        # transitively, as a prerequisite) for the unblock-value diagnostic.
        self._downstream = {c.tag: 0 for c in self.concepts}
        children: dict[str, list[str]] = {c.tag: [] for c in self.concepts}
        for c in self.concepts:
            for p in c.prereqs:
                if p in children:
                    children[p].append(c.tag)
        for c in self.concepts:
            self._downstream[c.tag] = self._count_downstream(c.tag, children, set())

    def _count_downstream(self, tag, children, seen) -> int:
        total = 0
        for ch in children.get(tag, []):
            if ch in seen:
                continue
            seen.add(ch)
            total += 1 + self._count_downstream(ch, children, seen)
        return total

    def get(self, tag: str) -> Concept:
        return self._by_tag[tag]

    def downstream_count(self, tag: str) -> int:
        return self._downstream.get(tag, 0)

    def concepts_at(self, level: str) -> list[Concept]:
        return [c for c in self.concepts if c.level == level]

    def fingerprint(self, concept: str, dimension: str, ex_type: str, variant: int) -> str:
        return f"{concept}|{dimension}|{ex_type}|{variant}"


def build_curriculum() -> Curriculum:
    """Construct the synthetic A1→B1 graph deterministically."""
    concepts: list[Concept] = []
    prev_unit_last: str | None = None  # last concept of the previous unit (gate)

    for level in LEVELS:
        n_units = UNITS_PER_LEVEL[level]
        base = LEVEL_BASE_DIFFICULTY[level]
        for u in range(1, n_units + 1):
            unit = f"{level}-U{u:02d}"
            unit_ramp = 0.03 * (u - 1)
            within_prev: str | None = None
            for ci, kind in enumerate(KINDS):
                tag = f"{level.lower()}.{unit[-3:].lower()}.{kind}"
                prereqs: list[str] = []
                if within_prev is not None:
                    prereqs.append(within_prev)          # chain inside the unit
                elif prev_unit_last is not None:
                    prereqs.append(prev_unit_last)        # checkpoint / level gate
                difficulty = round(
                    min(0.95, base + unit_ramp + 0.02 * ci), 3
                )
                concept = Concept(
                    tag=tag,
                    level=level,
                    unit=unit,
                    kind=kind,
                    required_dims=tuple(KIND_DIMENSIONS[kind]),
                    prereqs=tuple(prereqs),
                    base_difficulty=difficulty,
                )
                concepts.append(concept)
                within_prev = tag
            prev_unit_last = within_prev

    return Curriculum(concepts)
