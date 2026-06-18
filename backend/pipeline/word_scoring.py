"""Word-level pronunciation breakdown + human-readable phoneme drift labels.

Turns the flat phoneme alignment from ``scorer.py`` into per-word scores and
plain-language issues ("that vowel drifted toward the wrong sound"), so the lab
gives *coaching*, not just a number. Pure logic over phoneme lists — no audio,
fully unit-testable. The reference-phoneme lookup is injected so this module
stays decoupled from eSpeak.
"""
from __future__ import annotations

import re

from pipeline.scorer import classify_phoneme

_GREEK_WORD = re.compile(r"[Α-Ωα-ωΆΈΉΊΌΎΏάέήίόύώϊΐϋΰΪΫ]+")

# Phoneme groups that learners of Greek confuse, used to name the issue.
_VELAR_SERIES = {"ɡ", "g", "ɣ", "ʝ", "x", "k", "ç"}
_DENTAL_FRIC = {"θ", "ð", "t", "d", "s", "z", "f", "v"}


def describe_error(expected, produced, etype: str = "") -> dict:
    """Turn one alignment error into a readable issue + label."""
    exp = str(expected or "").strip()
    prod = str(produced or "").strip()
    if etype == "deletion" or not prod:
        return {"issue": "dropped", "detail": f"dropped the /{exp}/ sound", "expected": exp, "produced": ""}
    if etype == "insertion" or not exp:
        return {"issue": "added", "detail": f"added an extra /{prod}/", "expected": "", "produced": prod}
    # substitution
    ec, pc = classify_phoneme(exp), classify_phoneme(prod)
    if ec == "vowels" and pc == "vowels":
        issue, detail = "vowel_drift", f"/{prod}/ drifted toward the wrong vowel — aim for /{exp}/"
    elif {exp, prod} <= _VELAR_SERIES:
        issue, detail = "velar_series", f"Greek γ/χ/κ series: you said /{prod}/, target is /{exp}/"
    elif {exp, prod} <= _DENTAL_FRIC:
        issue, detail = "fricative", f"/{prod}/ vs /{exp}/ — mind the θ/δ-type fricative"
    else:
        issue, detail = "substitution", f"/{prod}/ should be /{exp}/"
    return {"issue": issue, "detail": detail, "expected": exp, "produced": prod}


def phoneme_issues(errors: list[dict], limit: int = 5) -> list[dict]:
    """Readable issues for the worst errors, de-duplicated by (issue, exp, prod)."""
    seen: set = set()
    out: list[dict] = []
    for e in (errors or []):
        d = describe_error(e.get("expected"), e.get("produced"), e.get("type") or "")
        key = (d["issue"], d["expected"], d["produced"])
        if key in seen:
            continue
        seen.add(key)
        out.append(d)
        if len(out) >= limit:
            break
    return out


def _status(score: float) -> str:
    return "good" if score >= 85 else "warn" if score >= 60 else "weak"


# Stress / length marks eSpeak may glue to a vowel token; strip before classing.
_STRESS_MARKS = "ˈˌ'ˑːˑ`´"


def _is_vowel(ref) -> bool:
    if ref is None:
        return False
    base = str(ref).strip().strip(_STRESS_MARKS)
    return classify_phoneme(base) == "vowels"


def _syllable_entry(pairs: list[dict]) -> dict:
    total_ref = sum(1 for p in pairs if p.get("ref") is not None)
    matches = sum(1 for p in pairs if p.get("ref") is not None and p.get("ref") == p.get("user"))
    score = round((matches / total_ref) * 100, 1) if total_ref else 0.0
    # Label from the target sounds (fall back to produced for insert-only chunks).
    label = "".join(str(p.get("ref") or p.get("user") or "") for p in pairs)
    return {
        "text": label,
        "score": score,
        "status": _status(score),
        "phonemes": [{"ref": p.get("ref"), "user": p.get("user")} for p in pairs],
    }


def _syllabify(pairs: list[dict]) -> list[dict]:
    """Group a word's aligned phonemes into syllables (onset-maximal).

    Each syllable centres on a vowel nucleus; intervocalic consonants attach to
    the *following* vowel (the open-syllable tendency in Greek), so "kalimera"
    breaks ka·li·me·ra. Pure logic over the ref/user pairs — testable, no audio.
    """
    syllables: list[list[dict]] = []
    current: list[dict] = []
    pending: list[dict] = []     # consonants seen since the last vowel
    has_vowel = False
    for p in pairs:
        if _is_vowel(p.get("ref")):
            if has_vowel:
                syllables.append(current)
                current = pending      # those consonants become the next onset
                pending = []
                has_vowel = False
            current.append(p)
            has_vowel = True
        elif has_vowel:
            pending.append(p)
        else:
            current.append(p)          # leading onset before any vowel
    if pending:
        current.extend(pending)
    if current:
        syllables.append(current)
    return [_syllable_entry(s) for s in syllables]


def word_scores(target_text: str, alignment: list[dict], get_ref_phonemes) -> list[dict]:
    """Split a flat phoneme alignment into per-word scores.

    ``alignment`` is the list of ``{"user","ref"}`` pairs from the scorer.
    ``get_ref_phonemes`` is ``callable(word) -> list[str]``.

    Robustness: word bucketing relies on the per-word reference phoneme counts
    summing to the number of reference phonemes actually present in the
    alignment. When they disagree (eSpeak can phonemize a phrase differently than
    its words in isolation), we fall back to a single whole-phrase entry rather
    than mis-attributing sounds.
    """
    words = _GREEK_WORD.findall(target_text or "")
    ref_in_alignment = sum(1 for p in alignment if p.get("ref") is not None)

    if len(words) <= 1:
        return [_score_bucket(words[0] if words else (target_text or "").strip(), alignment)]

    word_refs = [(w, get_ref_phonemes(w) or []) for w in words]
    if sum(len(r) for _, r in word_refs) != ref_in_alignment:
        # Counts disagree — don't guess word boundaries.
        return [_score_bucket(target_text.strip(), alignment)]

    buckets: list[list[dict]] = []
    wi = 0
    consumed = 0
    current: list[dict] = []
    for pair in alignment:
        current.append(pair)
        if pair.get("ref") is not None:
            consumed += 1
            if wi < len(word_refs) and consumed >= len(word_refs[wi][1]):
                buckets.append(current)
                current = []
                wi += 1
                consumed = 0
    if current:
        if buckets:
            buckets[-1].extend(current)  # trailing insertions attach to last word
        else:
            buckets.append(current)

    out = []
    for (w, _), bucket in zip(word_refs, buckets):
        out.append(_score_bucket(w, bucket))
    return out


def _score_bucket(word: str, pairs: list[dict]) -> dict:
    total_ref = sum(1 for p in pairs if p.get("ref") is not None)
    matches = sum(1 for p in pairs if p.get("ref") is not None and p.get("ref") == p.get("user"))
    score = round((matches / total_ref) * 100, 1) if total_ref else 0.0
    errors = []
    for p in pairs:
        u, r = p.get("user"), p.get("ref")
        if r is None:
            errors.append({"expected": None, "produced": u, "type": "insertion"})
        elif u is None:
            errors.append({"expected": r, "produced": None, "type": "deletion"})
        elif u != r:
            errors.append({"expected": r, "produced": u, "type": "substitution"})
    return {
        "text": word,
        "score": score,
        "status": _status(score),
        # Per-word aligned phonemes so the UI can highlight *where inside the
        # word* the sounds drifted (BoldVoice-style sound breakdown), not just a
        # word-level color. Same {ref,user} shape as the global alignment.
        "phonemes": [{"ref": p.get("ref"), "user": p.get("user")} for p in pairs],
        # Syllable chunks (ka·li·me·ra) so the UI can box the exact syllable that
        # drifted, BoldVoice-style, on top of the raw phoneme view.
        "syllables": _syllabify(pairs),
        "issues": phoneme_issues(errors, limit=3),
    }


def breakdown(target_text: str, scoring: dict, get_ref_phonemes) -> dict:
    """Top-level helper: per-word scores + overall readable issues."""
    alignment = scoring.get("alignment") or []
    return {
        "word_scores": word_scores(target_text, alignment, get_ref_phonemes),
        "phoneme_issues": phoneme_issues(scoring.get("errors") or []),
    }
