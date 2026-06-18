"""Item difficulty and ZPD targeting.

This is Phase D's foundation layer. It does not choose lessons by itself; it
gives later progression code a stable API for estimating an exercise's
difficulty and selecting a target difficulty from a learner ability estimate.
"""

from __future__ import annotations

import math
import re

from pipeline import exercise_types

DISCRIMINATION = 1.7
DEFAULT_P_CORE = 0.80
DEFAULT_SLIP = 0.05
ZPD_MARGIN = 0.28
STRETCH_OFFSET = 0.30
STRETCH_CAP = 0.92
WARMUP_MARGIN = 0.55

_TOKEN_RE = re.compile(r"[A-Za-zΑ-Ωα-ωΆ-Ώά-ώ]+", re.UNICODE)

_TYPE_BASE = {
    "learn": -0.55,
    "warmup_recognition": -0.35,
    "choose_meaning": -0.10,
    "choose_word": -0.05,
    "match_pairs": 0.00,
    "picture_choice": 0.00,
    "fill_blank": 0.18,
    "dialogue_cloze": 0.25,
    "comprehension": 0.28,
    "listening_comprehension": 0.34,
    "dictation": 0.42,
    "repeat": 0.46,
    "shadow": 0.52,
    "speak": 0.58,
    "recall": 0.65,
}

_DIM_BONUS = {
    "vocabulary": 0.00,
    "reading": 0.08,
    "grammar": 0.12,
    "listening": 0.16,
    "pronunciation": 0.22,
    "speaking": 0.28,
    "writing": 0.30,
}


def clamp_difficulty(value: float) -> float:
    return round(max(-1.5, min(1.6, float(value or 0.0))), 3)


def logit(p: float) -> float:
    p = max(0.01, min(0.99, float(p)))
    return math.log(p / (1.0 - p))


def target_difficulty(theta: float, p_success: float | None = DEFAULT_P_CORE,
                      discrimination: float = DISCRIMINATION) -> float:
    """Core target difficulty.

    Phase B tuned the live-use default as a margin (`theta - 0.28`) rather
    than the raw textbook inversion. Passing an explicit non-default
    ``p_success`` still exposes the Rasch/logistic formula for experiments:
    ``P(correct)=sigmoid(a*(theta-b))`` => ``b=theta-logit(p)/a``.
    """
    if p_success is None or abs(float(p_success) - DEFAULT_P_CORE) < 1e-9:
        return clamp_difficulty(float(theta or 0.0) - ZPD_MARGIN)
    return clamp_difficulty(float(theta or 0.0) - logit(p_success) / discrimination)


def warmup_difficulty(theta: float) -> float:
    return clamp_difficulty(float(theta or 0.0) - WARMUP_MARGIN)


def stretch_difficulty(theta: float) -> float:
    return clamp_difficulty(min(float(theta or 0.0) + STRETCH_OFFSET, STRETCH_CAP))


def _text(exercise: dict) -> str:
    bits = [
        exercise.get("prompt") or "",
        exercise.get("question") or "",
        exercise.get("greek") or "",
        exercise.get("english") or "",
        exercise.get("answer") or "",
        exercise.get("sentence") or "",
        exercise.get("example_el") or "",
    ]
    return " ".join(str(b) for b in bits if b)


def estimate_exercise_difficulty(exercise: dict, *, known_words: set[str] | None = None) -> float:
    """Heuristic difficulty for generated/curated exercises.

    It is intentionally simple in v1: type + routed dimension + text length +
    unseen-token pressure + answer-choice complexity. Later phases can calibrate
    this against real attempt outcomes.
    """
    exercise = exercise or {}
    ex_type = str(exercise.get("type") or exercise.get("exercise_type") or "choose_meaning")
    dim = exercise_types.dimension_key(
        exercise.get("dimension") or exercise.get("mastery_dimension") or exercise_types.mastery_dimension(ex_type)
    )
    text = _text(exercise)
    tokens = [t.lower() for t in _TOKEN_RE.findall(text)]
    known = {w.lower() for w in (known_words or set())}
    unknown = [t for t in tokens if known and t not in known]

    length_bonus = min(0.35, max(0, len(tokens) - 4) * 0.035)
    unknown_bonus = min(0.35, len(unknown) * 0.07)
    choices = exercise.get("choices") or []
    choice_bonus = min(0.18, max(0, len(choices) - 2) * 0.045) if isinstance(choices, list) else 0.0
    audio_bonus = 0.08 if exercise.get("audio") or dim == "listening" else 0.0

    return clamp_difficulty(
        _TYPE_BASE.get(ex_type, 0.10)
        + _DIM_BONUS.get(dim, 0.0)
        + length_bonus
        + unknown_bonus
        + choice_bonus
        + audio_bonus
    )


def slot_target(theta: float, slot: str = "core") -> float:
    slot = str(slot or "core").strip().lower()
    if slot in {"warmup", "review"}:
        return warmup_difficulty(theta)
    if slot == "stretch":
        return stretch_difficulty(theta)
    if slot == "assessment":
        return max(0.75, target_difficulty(theta, DEFAULT_P_CORE))
    return target_difficulty(theta, DEFAULT_P_CORE)
