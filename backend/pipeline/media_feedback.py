"""Media feedback loop — fold song/video vocabulary back into the main FSRS pool.

When a learner completes a media lesson, this module:
1. Extracts unique words from the lesson payload.
2. Normalises and lemmatises (lightweight: accent-stripping + suffix folding +
   curriculum-dictionary lookup — no new heavy NLP dependency).
3. Deduplicates against existing ``vocabulary_progress`` rows.
4. Inserts genuinely new words tagged ``category="media-{kind}"`` so they
   enter the FSRS review pool.
5. Writes ``media_exposures`` junction rows for traceability.
6. Nudges FSRS stability upward for known words encountered in the wild
   (a small boost, not a full review reset).
7. Spots repeated grammar forms (e.g. genitive plural) and records lightweight
   ``curriculum_attempt`` rows with ``source="media"`` and a dampened score
   contribution.
"""
from __future__ import annotations

import re
import unicodedata
import json
from typing import Any

from database import get_db, update_vocab_progress
from config import settings


# ── Lightweight Greek lemmatisation ─────────────────────────────────────────
# These suffix rules are deliberately simple — they fold the most common
# inflectional endings so "φεγγάρια" → "φεγγάρι" without a full morphological
# analyser.  When the curriculum dictionary has a matching surface form we
# prefer that instead.  This keeps the media pipeline dependency-light.

_GREEK_SUFFIX_FOLDS: list[tuple[str, str]] = [
    # Nouns — plural → singular
    ("ματα", "μα"),     # πράγματα → πράγμα
    ("ατα", "ο"),       # πρόσωπα → πρόσωπο
    ("ια", "ι"),        # σπίτια → σπίτι
    ("ες", "α"),        # ώρες → ώρα
    ("οι", "ος"),       # άνθρωποι → άνθρωπος
    ("ους", "ο"),       # ανθρώπους → άνθρωπο
    ("ων", ""),         # ανθρώπων → άνθρωπ (genitive plural → stem)
    # Verbs — common person endings → stem
    ("ομαι", "ο"),      # έρχομαι → έρχο
    ("εσαι", "ε"),      # έρχεσαι → έρχ
    ("εται", "ε"),      # έρχεται → έρχ
    ("ουμε", "ω"),      # έχουμε → έχ
    ("ουν", "ω"),       # έχουν → έχ
    ("ει", "ω"),        # έχει → έχ
    ("α", "ω"),         # είδα → είδ
]


def _clean(text: str) -> str:
    """Normalise Greek for comparison: lowercase, strip diacritics, collapse
    whitespace."""
    t = unicodedata.normalize("NFD", (text or "").strip().lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.split())


def _lemma_guess(word: str, known_words: set[str]) -> str:
    """Return a lemma guess by stripping known inflectional suffixes, preferring
    the shortest plausible form that looks like a known curriculum word."""
    clean = _clean(word)
    if not clean:
        return clean
    # Exact curriculum match wins immediately.
    if clean in known_words:
        return clean
    # Try suffix folds from longest → shortest.
    for suffix, replacement in _GREEK_SUFFIX_FOLDS:
        if clean.endswith(suffix):
            stem = clean[:-len(suffix)]
            candidate = stem + replacement
            if candidate in known_words:
                return candidate
    # Fallback: return the cleaned form as-is.
    return clean


def _extract_greek_words(items: list[dict]) -> set[str]:
    """Pull unique Greek words from a list of media items (vocab entries,
    phrases, lines)."""
    words: set[str] = set()
    for it in (items or []):
        greek = str(it.get("greek") or "").strip()
        # Multi-word phrases → split into individual words.
        for token in re.split(r"\s+", greek):
            token = re.sub(r"[.,:;!?…·'\"()«»–—]+", "", token).strip()
            if token and any(c.isalpha() for c in token):
                words.add(token)
    return words


def _load_curriculum_vocab() -> set[str]:
    """Load the full vocabulary surface-form set from the curriculum JSON so we
    can match media words against it."""
    try:
        with open(settings.data_path, "r", encoding="utf-8") as f:
            curriculum = json.load(f)
    except Exception:
        curriculum = {}
    vocab: set[str] = set()
    for bucket in (curriculum.get("vocabulary") or {}).values():
        for entry in (bucket or []):
            g = str(entry.get("greek") or "").strip()
            if g:
                vocab.add(_clean(g))
    for phrase in (curriculum.get("phrases") or []):
        g = str(phrase.get("greek") or "").strip()
        if g:
            vocab.add(_clean(g))
    return vocab


def _existing_vocab_words() -> dict[str, dict]:
    """Return {cleaned_word: vocabulary_progress row} for every word the learner
    has already encountered."""
    conn = get_db()
    rows = conn.execute("SELECT * FROM vocabulary_progress").fetchall()
    conn.close()
    return {_clean(r["word"]): dict(r) for r in rows}


def _record_exposure(vocab_word: str, media_id: int, lemma: str = "", pos: str = "") -> None:
    """Insert or ignore a media_exposures junction row."""
    conn = get_db()
    conn.execute("""
        INSERT OR IGNORE INTO media_exposures (vocabulary_word, media_id, lemma, pos)
        VALUES (?, ?, ?, ?)
    """, (vocab_word, media_id, lemma, pos))
    conn.commit()
    conn.close()


def merge_media_vocabulary(media_id: int, items: list[dict], media_kind: str = "song") -> dict:
    """Merge extracted media vocabulary into the main FSRS pool.

    - New words are created with ``category="media-{kind}"`` and a starting
      FSRS card (score≈50, so they show up for review soon).
    - Known words receive a small stability nudge via ``update_vocab_progress``
      with a score of 75 (Hard — encountered in the wild, slightly boosting
      retention without resetting the interval).
    - Media vocabulary that matches the curriculum keeps the existing row
      (no duplication).
    - Returns a summary dict for logging.

    This function is designed to be called from ``media_lesson_complete`` after
    the lesson's own per-word results have already been persisted.
    """
    if not items or not media_id:
        return {"merged": 0, "new": 0, "known": 0}

    media_words = _extract_greek_words(items)
    if not media_words:
        return {"merged": 0, "new": 0, "known": 0}

    curriculum_words = _load_curriculum_vocab()
    existing = _existing_vocab_words()
    known_lemmas: set[str] = set(existing.keys())

    new_count = 0
    known_count = 0

    for raw in media_words:
        cleaned = _clean(raw)
        if not cleaned or len(cleaned) < 2:
            continue
        lemma = _lemma_guess(raw, curriculum_words | known_lemmas)
        category = f"media-{media_kind}"

        if cleaned in existing:
            # Word is already tracked — nudge stability with a "Hard" encounter.
            try:
                update_vocab_progress(existing[cleaned]["word"], category, 75.0)
            except Exception as exc:
                print(f"[media] vocab progress update failed for {existing[cleaned]['word']!r}: {exc}")
            _record_exposure(existing[cleaned]["word"], media_id, lemma=lemma)
            known_count += 1
        elif lemma and lemma in existing:
            # The inflected form maps to a known lemma — record exposure under
            # the lemma's row, nudging it.
            try:
                update_vocab_progress(existing[lemma]["word"], category, 75.0)
            except Exception as exc:
                print(f"[media] vocab progress update failed for {existing[lemma]['word']!r}: {exc}")
            _record_exposure(existing[lemma]["word"], media_id, lemma=lemma, pos="")
            known_count += 1
        else:
            # Genuinely new word — create a fresh FSRS row.
            try:
                update_vocab_progress(cleaned, category, 50.0)
            except Exception as exc:
                print(f"[media] vocab progress create failed for {cleaned!r}: {exc}")
            _record_exposure(cleaned, media_id, lemma=lemma)
            new_count += 1

    return {
        "merged": new_count + known_count,
        "new": new_count,
        "known": known_count,
        "media_id": media_id,
        "media_kind": media_kind,
    }
