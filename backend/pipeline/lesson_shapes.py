"""Lesson shapes (Phase 3) — kill worksheet fatigue.

A taught node is no longer one fixed 10-step template. There are four shapes,
each preserving the **input → output arc** and the **mastery gate**, but varying
which exercise types fill the slots and how many:

- ``new_concept``      — full teach-and-practice (the original shape).
- ``consolidation``    — fewer items, mostly production + review, light teaching.
- ``story``            — comprehensible input passage + comprehension/target checks,
                          lower spoken requirement.
- ``conversation_heavy`` — short teach + extended spoken roleplay core.

This module owns: the shape registry, deterministic shape **selection** from
learner signals (Mastery Engine §10), the shape-aware **pass condition**, and the
shape-aware **validation** that replaces "exactly 10 exercises" (schema §10). It
never authors lesson bodies — `pipeline.media` fills each shape's slots.
"""
from __future__ import annotations

# Node kinds whose lessons include spoken ("speak to a person") practice. Kept in
# sync with media._SPEAKING_KINDS.
SPEAKING_KINDS = {"pronunciation", "conversation_challenge", "sentence_builder", "lesson", "boss_challenge"}

# Exercise types that count as teaching/input (the "objective"/seed slot) and as
# scored practice. `comprehension`/`dictation` land in Phase 4 but are recognized
# here so shape validation already accepts them.
INPUT_TYPES = {"learn", "story", "comprehension"}
SCORED_TYPES = {
    "choose_meaning", "choose_word", "fill_blank", "speak", "recall",
    "warmup_recognition", "comprehension", "listening_comprehension", "dictation", "match_pairs",
    "dialogue_cloze", "shadow",
}
CHOICE_TYPES = {"choose_meaning", "choose_word", "fill_blank", "picture_choice", "dialogue_cloze"}

SHAPES = {
    "new_concept": {
        "label": "New concept",
        "count_range": (8, 40),
        "min_correct": 8,
        "includes_spoken": True,   # gated when the node kind is spoken
        "requires_spoken": False,  # validation: not hard-required (e.g. vocab nodes)
        "summary": "Full teach-and-practice for a new focus.",
    },
    "consolidation": {
        "label": "Consolidation",
        "count_range": (5, 28),
        "min_correct": 6,
        "includes_spoken": True,
        "requires_spoken": False,
        "summary": "Lighter teaching, mostly production + review of recent items.",
    },
    "story": {
        "label": "Story / input",
        "count_range": (5, 30),
        "min_correct": 6,
        "includes_spoken": False,  # lower spoken requirement — coached, not gated
        "requires_spoken": False,
        "summary": "Comprehensible input passage with comprehension checks.",
    },
    "conversation_heavy": {
        "label": "Conversation",
        "count_range": (3, 24),
        "min_correct": 6,
        "includes_spoken": True,
        "requires_spoken": True,   # the roleplay core must include spoken slots
        "summary": "Short teach, then an extended spoken roleplay.",
    },
}
DEFAULT_SHAPE = "new_concept"


def default_shape_for_kind(kind: str) -> str:
    """The shape a node kind takes absent any learner signal."""
    if kind in ("conversation_challenge", "boss_challenge"):
        return "conversation_heavy"
    if kind == "review":
        return "consolidation"
    return DEFAULT_SHAPE


def pick_shape(kind: str, signals: dict | None = None) -> tuple[str, str]:
    """Deterministically select a shape from the node kind + learner state and
    return ``(shape, one_line_reason)`` (Mastery Engine §10 routing)."""
    signals = signals or {}
    if kind in ("conversation_challenge", "boss_challenge"):
        return "conversation_heavy", "Roleplay node — lead with extended speaking."
    if kind == "review":
        return "consolidation", "Review node — reinforce recent items with production."

    # Taught lesson kinds (lesson / vocabulary / pronunciation / sentence_builder).
    if signals.get("near_checkpoint"):
        return "conversation_heavy", "Checkpoint is close — rehearse speaking under pressure."
    if int(signals.get("weak_count") or 0) >= 3:
        return "consolidation", "Several weak items — consolidate before new material."
    if signals.get("low_input_variety"):
        return "story", "Time for input — a short story builds comprehension."
    return "new_concept", "New focus — full teach-and-practice lesson."


def signals_from_snapshot(snapshot: dict | None, near_checkpoint: bool = False) -> dict:
    """Derive the deterministic shape-selection signals from the Home snapshot."""
    snapshot = snapshot or {}
    weak_count = len(snapshot.get("weak_concepts") or [])
    due_count = int(snapshot.get("due_count") or 0)
    overall = float(snapshot.get("overall_progress") or 0)
    # "Keeping up and mid-progress" → a good moment for an input/story lesson.
    low_input_variety = (due_count == 0 and weak_count < 2 and 0 < overall < 85)
    return {
        "weak_count": weak_count,
        "due_count": due_count,
        "near_checkpoint": bool(near_checkpoint),
        "low_input_variety": low_input_variety,
    }


def pass_condition(shape: str, kind: str = "") -> dict:
    """Shape-aware pass rule. Still mastery-gated; spoken gated only where the
    shape includes it AND the node kind is a spoken kind."""
    spec = SHAPES.get(shape) or SHAPES[DEFAULT_SHAPE]
    includes_spoken = bool(spec["includes_spoken"]) and kind in SPEAKING_KINDS
    return {
        "lesson_shape": shape,
        "min_exercises_correct": spec["min_correct"],
        "gop_target": 0.80 if includes_spoken else None,
        "includes_spoken": includes_spoken,
    }


def validate_lesson(exercises: list | None, shape: str) -> tuple[bool, list[str]]:
    """Shape-aware validation (replaces "exactly 10 exercises"). Accepts any
    sequence the shape defines; still rejects malformed/empty nodes.

    Checks: known shape, non-empty, size within the shape's range, ≥1 teaching/
    input slot (objective/seed), ≥1 scored exercise, no malformed choice items,
    and a spoken slot when the shape requires one."""
    errors: list[str] = []
    spec = SHAPES.get(shape)
    if not spec:
        return False, [f"unknown lesson_shape '{shape}'"]
    exercises = exercises or []
    if not exercises:
        return False, ["no exercises"]

    lo, hi = spec["count_range"]
    if not (lo <= len(exercises) <= hi):
        errors.append(f"{shape} expects {lo}-{hi} exercises, got {len(exercises)}")

    types = [e.get("type") for e in exercises if isinstance(e, dict)]
    if not any(t in INPUT_TYPES for t in types):
        errors.append("missing teaching/input step (objective/seed)")
    if not any(t in SCORED_TYPES for t in types):
        errors.append("missing scored exercise")

    for e in exercises:
        if not isinstance(e, dict) or not e.get("type"):
            errors.append("malformed exercise (missing type)")
            break
        t = e.get("type")
        if t in CHOICE_TYPES and not (e.get("answer") and e.get("choices")):
            errors.append(f"malformed {t} exercise (needs answer + choices)")
            break
        if t == "match_pairs" and len(e.get("pairs") or []) < 2:
            errors.append("malformed match_pairs exercise (needs ≥2 pairs)")
            break
        if t == "dictation" and not e.get("answer"):
            errors.append("malformed dictation exercise (needs answer)")
            break
        if t == "comprehension" and not (e.get("answer") and e.get("choices")):
            errors.append("malformed comprehension exercise (needs answer + choices)")
            break

    if spec["requires_spoken"] and "speak" not in types:
        errors.append(f"{shape} requires a spoken step")

    return (len(errors) == 0, errors)
