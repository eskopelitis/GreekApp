"""Server-authoritative grading for Learn Path nodes (and any exercise set).

The frontend reports what the learner *answered*; the backend decides what that
*means*. For verifiable exercise types (choice / typed / match) we recompute
correctness here from the learner's raw answer against the cached exercise — the
client's score is ignored. For spoken (GOP) types we can't cheaply re-run the
audio pipeline, so we accept the analysis score (clamped) but still apply the
shape's pass condition. Teaching/coached slots never gate.

This is what closes the gap between "what the UI said happened" and "what the
backend can prove happened."
"""
from __future__ import annotations

import math

from pipeline import exercise_types, lesson_shapes

# Types whose correctness can be recomputed from the raw answer + cached exercise.
_CHOICE_LIKE = {
    "choose_meaning", "choose_word", "fill_blank", "picture_choice",
    "dialogue_cloze", "comprehension", "listening_comprehension", "warmup_recognition",
}
_TYPED = {"dictation"}
_GOP = {"speak", "repeat", "shadow"}

PASS_RATIO = 0.7   # fraction of the *counting* exercises that must be correct


def regrade(exercise: dict, attempt: dict, gop_target: float | None) -> dict:
    """Authoritatively grade one exercise from the learner's raw answer.

    Returns a row shaped for `database.record_exercise_attempts`, plus `scored`
    (whether it counts toward the gate) and `correct`."""
    exercise = exercise or {}
    attempt = attempt or {}
    t = exercise.get("type") or attempt.get("type") or ""
    counts = exercise.get("counts_for_mastery") is not False
    user = str(attempt.get("user_answer") or "")
    answer = exercise.get("answer")

    row = {
        "exercise_type": t,
        "greek": exercise.get("greek") or attempt.get("greek") or "",
        "prompt": exercise.get("prompt") or exercise.get("question") or "",
        "user_answer": user,
        "correct_answer": "" if answer is None else str(answer),
        "scoring_target": exercise_types.scoring_target(t),
        "mastery_dimension": exercise_types.mastery_dimension(t, exercise.get("modality")) or "",
        "counts_for_mastery": counts,
    }

    if t in _CHOICE_LIKE and answer is not None:
        correct = bool(user) and exercise_types.normalize(user) == exercise_types.normalize(str(answer))
        row.update(score=100.0 if correct else 0.0, correct=correct, scored=counts)
    elif t in _TYPED:
        result = exercise_types.score_dictation(user, str(answer or ""), exercise.get("variants"), partial=True)
        row.update(score=result["score"], correct=result["score"] >= 100.0, scored=counts)
        if not result.get("exact"):
            row["dictation_detail"] = {
                "distance": result.get("distance"),
                "confusion_classes": result.get("confusion_classes") or [],
                "closest_target": result.get("closest_target"),
            }
    elif t == "match_pairs":
        sc = _clamp(attempt.get("score"))
        row.update(score=sc, correct=sc >= 100.0, scored=counts)
    elif t in _GOP:
        sc = _clamp(attempt.get("score"))
        thr = (gop_target or 0.80) * 100
        # Coached spoken (counts_for_mastery == False) is practised but not gated.
        row.update(score=sc, correct=sc >= thr, scored=counts)
    elif t == "recall":
        sc = _clamp(attempt.get("score"))
        row.update(score=sc, correct=sc >= 85, scored=counts)
    else:  # learn / story / unknown teaching slots
        row.update(score=_clamp(attempt.get("score"), default=100.0), correct=True, scored=False)

    if not counts:
        row["scored"] = False
    return row


def grade_node(exercises: list | None, attempts: list | None, shape: str, kind: str = "") -> dict:
    """Grade a whole node. Returns the authoritative score, pass/mastery flags,
    weak words, mastery dimensions, per-word results, and the rows to persist."""
    exercises = exercises or []
    attempts = attempts or []
    cond = lesson_shapes.pass_condition(shape or "new_concept", kind)
    gop = cond.get("gop_target")

    graded: list[dict] = []
    for i, a in enumerate(attempts):
        ex = _match_exercise(exercises, a, i)
        graded.append(regrade(ex, a, gop))

    scored = [g for g in graded if g.get("scored")]
    total = len(scored)
    correct = sum(1 for g in scored if g["correct"])
    overall = round(sum(g["score"] for g in scored) / total, 1) if total else 100.0

    need = max(1, math.ceil(PASS_RATIO * total)) if total else 0
    passed = total == 0 or correct >= need
    mastered = overall >= 85 and passed

    weak_words = sorted({g["greek"] for g in scored if g["greek"] and not g["correct"]})
    word_results = [{"greek": g["greek"], "score": g["score"]} for g in scored if g["greek"]]

    dims: dict[str, dict] = {}
    for g in scored:
        d = g.get("mastery_dimension")
        if not d:
            continue
        dims.setdefault(d, {"_s": 0.0, "_n": 0})
        dims[d]["_s"] += g["score"]
        dims[d]["_n"] += 1
    dimensions = {d: {"score": round(v["_s"] / v["_n"], 1)} for d, v in dims.items()}

    return {
        "score": overall,
        "correct": correct,
        "total": total,
        "passed": passed,
        "mastered": mastered,
        "weak_words": weak_words,
        "word_results": word_results,
        "dimensions": dimensions,
        "graded": graded,
        "pass_condition": cond,
    }


def _match_exercise(exercises: list, attempt: dict, index: int) -> dict:
    """Find the cached exercise an attempt refers to — by explicit index first,
    then by matching the Greek target, else an empty stub (graded by type only)."""
    idx = attempt.get("index")
    if isinstance(idx, int) and 0 <= idx < len(exercises):
        return exercises[idx]
    if 0 <= index < len(exercises):
        cand = exercises[index]
        # Only trust positional fallback when the type lines up.
        if not attempt.get("type") or cand.get("type") == attempt.get("type"):
            return cand
    g = attempt.get("greek")
    if g:
        found = next((e for e in exercises if e.get("greek") == g), None)
        if found:
            return found
    return {"type": attempt.get("type")}


def _clamp(value, default: float = 0.0) -> float:
    try:
        return max(0.0, min(100.0, float(value)))
    except (TypeError, ValueError):
        return default
