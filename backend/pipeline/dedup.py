"""Exact item identity and served-item de-duplication.

Phase C intentionally starts with exact fingerprints only. Semantic near-dup
detection is deferred so the first implementation has no embedding dependency.

Important: Greek diacritics are preserved. ``πότε`` and ``ποτέ`` must hash
differently because lexical stress is a real learning target.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata

from database import (
    fingerprint_seen_elsewhere,
    record_served_items,
)
from pipeline import exercise_types

_WS = re.compile(r"\s+")


def _clean(value) -> str:
    if value is None:
        text = ""
    elif isinstance(value, (dict, list, tuple)):
        text = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    else:
        text = str(value)
    text = unicodedata.normalize("NFC", text)
    return _WS.sub(" ", text).strip()


def _choice_payload(exercise: dict) -> str:
    raw = exercise.get("choices")
    if raw is None:
        raw = exercise.get("pairs")
    if raw is None:
        raw = exercise.get("variants")
    if raw is None:
        return ""
    if not isinstance(raw, list):
        raw = [raw]
    return json.dumps(sorted(_clean(x) for x in raw), ensure_ascii=False, separators=(",", ":"))


def exact_fingerprint(exercise: dict, *, concept_tag: str = "") -> str:
    """Stable SHA-1 over the learning identity of one exercise.

    We include the Greek/English surfaces in addition to prompt/answer so
    teaching slots like ``learn`` and pair-matching items still get meaningful
    identities.
    """
    exercise = exercise or {}
    parts = [
        _clean(concept_tag or exercise.get("concept_tag") or ""),
        _clean(exercise.get("type") or exercise.get("exercise_type") or ""),
        _clean(exercise.get("prompt") or exercise.get("question") or ""),
        _clean(exercise.get("greek") or ""),
        _clean(exercise.get("english") or ""),
        _clean(exercise.get("answer") or exercise.get("correct_answer") or ""),
        _choice_payload(exercise),
    ]
    payload = "\u001f".join(parts)
    return hashlib.sha1(payload.encode("utf-8")).hexdigest()


def annotate_exercise(exercise: dict, *, concept_tag: str = "", dimension: str = "",
                      lesson_id: str = "") -> dict:
    item = dict(exercise or {})
    item_concept = concept_tag or item.get("concept_tag") or ""
    item_dimension = dimension or item.get("mastery_dimension") or ""
    if item_dimension.endswith("_mastery"):
        item_dimension = exercise_types.dimension_key(item_dimension)
    fp = exact_fingerprint(item, concept_tag=item_concept)
    item["fp_exact"] = fp
    item["item_fingerprint"] = fp
    if item_concept and not item.get("concept_tag"):
        item["concept_tag"] = item_concept
    if item_dimension and not item.get("dimension"):
        item["dimension"] = item_dimension
    if lesson_id:
        item["lesson_id"] = lesson_id
    return item


def annotate_exercises(exercises: list, *, concept_tag: str = "", dimension: str = "",
                       lesson_id: str = "") -> list[dict]:
    return [
        annotate_exercise(e, concept_tag=concept_tag, dimension=dimension, lesson_id=lesson_id)
        for e in (exercises or [])
        if isinstance(e, dict)
    ]


def dedupe_exact(exercises: list) -> list[dict]:
    """Remove exact repeats while preserving the lesson order."""
    seen: set[str] = set()
    out = []
    for e in exercises or []:
        if not isinstance(e, dict):
            continue
        fp = e.get("fp_exact") or e.get("item_fingerprint") or exact_fingerprint(e)
        if fp in seen:
            continue
        seen.add(fp)
        out.append(e)
    return out


def is_novel(exercise_or_fp, *, lesson_id: str = "", user_id: str = "local") -> bool:
    fp = exercise_or_fp if isinstance(exercise_or_fp, str) else exact_fingerprint(exercise_or_fp or {})
    return not fingerprint_seen_elsewhere(fp, lesson_id=lesson_id, user_id=user_id)


def record_served_exercises(exercises: list, *, lesson_id: str, concept_tag: str = "",
                            dimension: str = "", user_id: str = "local",
                            outcome: str = "served") -> int:
    rows = []
    for e in exercises or []:
        if not isinstance(e, dict):
            continue
        fp = e.get("fp_exact") or e.get("item_fingerprint") or exact_fingerprint(e, concept_tag=concept_tag)
        rows.append({
            "user_id": user_id,
            "fingerprint": fp,
            "concept_tag": e.get("concept_tag") or concept_tag,
            "dimension": e.get("dimension") or e.get("mastery_dimension") or dimension,
            "exercise_type": e.get("type") or e.get("exercise_type") or "",
            "lesson_id": lesson_id,
            "outcome": outcome,
        })
    return record_served_items(rows, user_id=user_id, lesson_id=lesson_id, outcome=outcome)


def prepare_served_exercises(exercises: list, *, lesson_id: str, concept_tag: str = "",
                             dimension: str = "", user_id: str = "local") -> list[dict]:
    """Annotate and record the exercises as served.

    This helper is intentionally tolerant: if recording fails at a higher call
    site, lesson delivery should still proceed. Callers that need strictness can
    use ``annotate_exercises`` + ``record_served_exercises`` separately.
    """
    annotated = dedupe_exact(annotate_exercises(
        exercises,
        concept_tag=concept_tag,
        dimension=dimension,
        lesson_id=lesson_id,
    ))
    try:
        record_served_exercises(
            annotated,
            lesson_id=lesson_id,
            concept_tag=concept_tag,
            dimension=dimension,
            user_id=user_id,
        )
    except Exception as exc:
        print(f"[dedup] served-item recording skipped: {type(exc).__name__}: {exc}")
    return annotated
