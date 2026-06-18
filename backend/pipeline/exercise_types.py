"""Exercise types, scoring targets, and mastery routing (Phase 4).

Covers the *input half* of acquisition with six new exercise types alongside the
existing ones. Each type declares a ``scoring_target`` and routes to a mastery
dimension (Mastery Engine §2–3):

    scoring_target → mastery routing
    exact_match            → vocabulary / grammar / listening (by type)
    gop>=0.80              → pronunciation
    comprehension_match    → reading / listening

This module is the single source of truth for "which dimension does a result
update," plus the deterministic, accent-tolerant scorer for `dictation`.
"""
from __future__ import annotations

import unicodedata

# type → scoring_target (schema §5). "none" = not scored (teaching/input slots).
SCORING_TARGET = {
    "learn": "none",
    "story": "none",
    "warmup_recognition": "recognition",
    "choose_meaning": "exact_match",
    "choose_word": "exact_match",
    "fill_blank": "exact_match",
    "recall": "self_report",
    "speak": "gop>=0.80",
    "repeat": "gop>=0.80",
    # ── Phase 4 ──
    "dictation": "exact_match",
    "match_pairs": "exact_match",
    "picture_choice": "exact_match",
    "dialogue_cloze": "exact_match",
    "shadow": "gop>=0.80",
    "comprehension": "comprehension_match",
    "listening_comprehension": "comprehension_match",
}

# type → mastery dimension it updates (Mastery Engine §2).
MASTERY_DIMENSION = {
    "warmup_recognition": "vocabulary_mastery",
    "choose_meaning": "vocabulary_mastery",
    "choose_word": "vocabulary_mastery",
    "fill_blank": "grammar_mastery",
    "recall": "pronunciation_mastery",
    "speak": "pronunciation_mastery",
    "repeat": "pronunciation_mastery",
    # ── Phase 4 ──
    "dictation": "listening_mastery",
    "match_pairs": "vocabulary_mastery",
    "picture_choice": "vocabulary_mastery",
    "dialogue_cloze": "grammar_mastery",
    "shadow": "pronunciation_mastery",
    "comprehension": "reading_mastery",
    "listening_comprehension": "listening_mastery",
}

# mastery dimension → CEFR section key the curriculum engine records against.
DIMENSION_TO_SECTION = {
    "vocabulary_mastery": "vocabulary",
    "grammar_mastery": "grammar",
    "pronunciation_mastery": "pronunciation",
    "sentence_structure_mastery": "grammar",
    "conversation_mastery": "speaking",
    "listening_mastery": "listening",
    "reading_mastery": "reading",
    "writing_mastery": "writing",
}

DIMENSION_KEY = {
    "vocabulary_mastery": "vocabulary",
    "grammar_mastery": "grammar",
    "pronunciation_mastery": "pronunciation",
    "sentence_structure_mastery": "grammar",
    "conversation_mastery": "speaking",
    "listening_mastery": "listening",
    "reading_mastery": "reading",
    "writing_mastery": "writing",
}


def scoring_target(ex_type: str) -> str:
    return SCORING_TARGET.get(ex_type, "exact_match")


def mastery_dimension(ex_type: str, modality: str | None = None) -> str | None:
    """The dimension a type updates. `comprehension` flips to listening when its
    modality is audio."""
    if ex_type == "comprehension" and modality == "listen":
        return "listening_mastery"
    return MASTERY_DIMENSION.get(ex_type)


def dimension_key(dimension: str | None) -> str:
    """Normalize legacy ``*_mastery`` labels to the canonical short dimension."""
    clean = str(dimension or "").strip().lower()
    if clean in DIMENSION_KEY:
        return DIMENSION_KEY[clean]
    if clean.endswith("_mastery"):
        return clean[:-8]
    return clean


def dimension_to_section(dimension: str) -> str:
    if dimension in DIMENSION_TO_SECTION:
        return DIMENSION_TO_SECTION[dimension]
    dim = dimension_key(dimension)
    return dim if dim in {"vocabulary", "grammar", "pronunciation", "listening", "reading", "speaking", "writing"} else "vocabulary"


def attach_metadata(exercise: dict) -> dict:
    """Stamp an exercise with its scoring_target + mastery_dimension so the
    renderer and the engine agree on how to score and route it."""
    if not isinstance(exercise, dict):
        return exercise
    t = exercise.get("type")
    target = scoring_target(t)
    if target and target != "none":
        exercise.setdefault("scoring_target", target)
    dim = mastery_dimension(t, exercise.get("modality"))
    if dim:
        exercise.setdefault("mastery_dimension", dim)
    return exercise


def normalize(text: str) -> str:
    """Accent- and punctuation-insensitive normalization for exact_match
    (dictation/cloze). Greek diacritics and case are folded; spaces collapse."""
    text = unicodedata.normalize("NFD", (text or "").strip().lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    kept = "".join(c if (c.isalnum() or c.isspace()) else " " for c in text)
    return " ".join(kept.split())


# ── Modern Greek homophone / spelling confusion classes ──────────────
# Groups the learner can confuse in dictation, because all members of a group
# map to the same phoneme in Modern Greek.  The system flags the specific class
# so the post-lesson report can say "you mixed up ι/η/υ/ει/οι" instead of just
# "wrong".  Orthographic-only; we never penalise a learner for a phonologically
# transparent confusion at beginner level.
GREEK_HOMOPHONE_CLASSES: dict[str, str] = {
    "ι": "i_vowel", "η": "i_vowel", "υ": "i_vowel", "ει": "i_vowel",
    "οι": "i_vowel", "υι": "i_vowel",
    "ο": "o_vowel", "ω": "o_vowel",
    "ε": "e_vowel", "αι": "e_vowel",
    "γκ": "g_cluster", "γγ": "g_cluster",
    "μπ": "b_cluster", "ντ": "d_cluster",
    "τζ": "dz_cluster", "τσ": "ts_cluster",
}
HOMOPHONE_GROUPS: list[set[str]] = [
    {"ι", "η", "υ", "ει", "οι", "υι"},
    {"ο", "ω"},
    {"ε", "αι"},
    {"γκ", "γγ"},
    {"μπ", "μπ"},
    {"ντ", "ντ"},
    {"τζ", "τσ"},
]


def homophone_class(grapheme: str) -> str | None:
    """Return the confusion group label for a Greek grapheme, or None."""
    return GREEK_HOMOPHONE_CLASSES.get((grapheme or "").strip().lower())


def _confused_homophone_groups(cleaned: str, target: str) -> set[str]:
    """Which homophone groups differ between `cleaned` and `target` after
    stripping diacritics (both are pre-normalised).  Only fires when the two
    strings have the same length, which is a quick guard against over-calling a
    spelling confusion on a completely different answer."""
    if len(cleaned) != len(target):
        return set()
    groups: set[str] = set()
    for c1, c2 in zip(cleaned, target):
        if c1 == c2:
            continue
        hc1 = homophone_class(c1)
        hc2 = homophone_class(c2)
        if hc1:
            groups.add(hc1)
        if hc2:
            groups.add(hc2)
    return groups


def score_dictation(response: str, answer: str, variants: list | None = None, *,
                    partial: bool = False) -> dict:
    """Score a dictation/typed answer.

    Full-match (default): 100.0 on an accent-tolerant exact match, else 0.0.
    ``partial=True``: returns a rich dict with a Levenshtein-based score,
    confusion classes, and edit distance so the report can surface *why* the
    answer was close but not exact."""
    resp_n = normalize(response)
    targets = {normalize(answer)} | {normalize(v) for v in (variants or [])}
    exact = resp_n in targets and bool(resp_n)

    # ── fast path (no partial-credit metadata needed) ──────────────────
    if not partial:
        return {"score": 100.0 if exact else 0.0, "exact": exact}

    # ── partial-credit path ────────────────────────────────────────────
    if exact:
        return {"score": 100.0, "exact": True, "distance": 0,
                "confusion_classes": [], "max_len": len(resp_n)}

    import editdistance
    best_target = min(targets, key=lambda t: editdistance.eval(resp_n, t)) if targets else normalize(answer)
    dist = editdistance.eval(resp_n, best_target)
    max_len = max(len(resp_n), len(best_target), 1)
    raw = max(0.0, 100.0 * (1.0 - dist / max_len))
    # Floor at 30 % so a completely wrong answer still shows *some* effort.
    score = max(30.0, round(raw, 1))
    confused = sorted(_confused_homophone_groups(resp_n, best_target))
    return {
        "score": score,
        "exact": False,
        "distance": dist,
        "confusion_classes": confused,
        "max_len": max_len,
        "closest_target": best_target,
    }
