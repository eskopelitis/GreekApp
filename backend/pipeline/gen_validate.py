"""Generation validation gauntlet (Phase G foundation).

DeepSeek or deterministic builders may propose exercises, but this module is
the narrow gate before caching/serving: schema sanity, exact de-dup,
difficulty-band checks, and answer-shape checks. It is intentionally dependency
light; Pydantic can be layered in later if needed.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from pipeline import dedup, difficulty, exercise_types

SCHEMA_VERSION = "gen-validate-v1"

_REQUIRES_ANSWER = {
    "choose_meaning",
    "choose_word",
    "fill_blank",
    "dialogue_cloze",
    "picture_choice",
    "listening_comprehension",
    "comprehension",
    "dictation",
}


@dataclass
class ValidationResult:
    ok: bool
    exercises: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    version: str = SCHEMA_VERSION

    def as_dict(self) -> dict:
        return {
            "ok": self.ok,
            "exercises": self.exercises,
            "errors": self.errors,
            "version": self.version,
        }


def _error(index: int, msg: str) -> str:
    return f"exercise[{index}]: {msg}"


def validate_exercise(exercise: dict, *, index: int = 0, lesson_id: str = "",
                      concept_tag: str = "", target_b: float | None = None,
                      tolerance: float = 0.65, check_served: bool = True) -> tuple[dict | None, list[str]]:
    errors: list[str] = []
    if not isinstance(exercise, dict):
        return None, [_error(index, "must be an object")]

    item = dict(exercise)
    ex_type = str(item.get("type") or "").strip()
    if not ex_type:
        errors.append(_error(index, "missing type"))
    if ex_type not in exercise_types.SCORING_TARGET:
        errors.append(_error(index, f"unknown type {ex_type!r}"))

    if ex_type in _REQUIRES_ANSWER and not str(item.get("answer") or item.get("correct_answer") or "").strip():
        errors.append(_error(index, "missing answer"))

    choices = item.get("choices")
    answer = item.get("answer") or item.get("correct_answer")
    if choices is not None:
        if not isinstance(choices, list) or len(choices) < 2:
            errors.append(_error(index, "choices must contain at least two options"))
        elif answer is not None and str(answer) not in [str(c) for c in choices]:
            errors.append(_error(index, "answer must appear exactly in choices"))

    if ex_type == "fill_blank":
        prompt = str(item.get("prompt") or "")
        if "___" not in prompt and "____" not in prompt and "…" not in prompt:
            errors.append(_error(index, "fill_blank prompt must contain a blank"))

    item = dedup.annotate_exercise(item, concept_tag=concept_tag, lesson_id=lesson_id)
    if check_served and not dedup.is_novel(item["fp_exact"], lesson_id=lesson_id):
        errors.append(_error(index, "duplicate exact fingerprint served in another lesson"))

    estimated = difficulty.estimate_exercise_difficulty(item)
    item["difficulty"] = estimated
    if target_b is not None and abs(estimated - float(target_b)) > tolerance:
        errors.append(_error(index, f"difficulty {estimated} outside target band {target_b}±{tolerance}"))

    item["schema_version"] = SCHEMA_VERSION
    return item, errors


def validate_lesson(exercises: list, *, lesson_id: str = "", concept_tag: str = "",
                    target_b: float | None = None, tolerance: float = 0.65,
                    check_served: bool = True) -> ValidationResult:
    out: list[dict] = []
    errors: list[str] = []
    batch_seen: set[str] = set()
    for i, exercise in enumerate(exercises or []):
        item, item_errors = validate_exercise(
            exercise,
            index=i,
            lesson_id=lesson_id,
            concept_tag=concept_tag,
            target_b=target_b,
            tolerance=tolerance,
            check_served=check_served,
        )
        errors.extend(item_errors)
        if item is None:
            continue
        fp = item.get("fp_exact") or ""
        if fp in batch_seen:
            errors.append(_error(i, "duplicate exact fingerprint within lesson"))
        batch_seen.add(fp)
        out.append(item)
    return ValidationResult(ok=not errors, exercises=out, errors=errors)


def fallback_exercise(*, concept_tag: str = "fallback.general", lesson_id: str = "",
                      prompt: str = "γεια", answer: str = "hello") -> dict:
    item = {
        "type": "choose_meaning",
        "greek": prompt,
        "prompt": prompt,
        "answer": answer,
        "choices": [answer, "water", "coffee", "yes"],
        "counts_for_mastery": True,
        "source": "fallback",
    }
    return dedup.annotate_exercise(item, concept_tag=concept_tag, lesson_id=lesson_id)


def validate_or_fallback(exercises: list, *, lesson_id: str = "", concept_tag: str = "",
                         target_b: float | None = None) -> dict:
    result = validate_lesson(
        exercises,
        lesson_id=lesson_id,
        concept_tag=concept_tag,
        target_b=target_b,
    )
    if result.ok and result.exercises:
        return result.as_dict()
    fb = fallback_exercise(concept_tag=concept_tag, lesson_id=lesson_id)
    return ValidationResult(ok=False, exercises=[fb], errors=result.errors or ["empty lesson"]).as_dict()
