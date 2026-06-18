from typing import List


def align_sequences(seq1: List[str], seq2: List[str]) -> List[tuple]:
    """
    Align two phoneme sequences using Needleman-Wunsch dynamic programming.
    Returns list of (user_phoneme, ref_phoneme) pairs, with None for gaps.
    """
    n, m = len(seq1), len(seq2)
    GAP = -1
    MATCH = 2
    MISMATCH = -1

    # Build score matrix
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i * GAP
    for j in range(m + 1):
        dp[0][j] = j * GAP

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            match = dp[i-1][j-1] + (MATCH if seq1[i-1] == seq2[j-1] else MISMATCH)
            delete = dp[i-1][j] + GAP
            insert = dp[i][j-1] + GAP
            dp[i][j] = max(match, delete, insert)

    # Traceback
    alignment = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0:
            score = MATCH if seq1[i-1] == seq2[j-1] else MISMATCH
            if dp[i][j] == dp[i-1][j-1] + score:
                alignment.append((seq1[i-1], seq2[j-1]))
                i -= 1
                j -= 1
            elif dp[i][j] == dp[i-1][j] + GAP:
                alignment.append((seq1[i-1], None))
                i -= 1
            else:
                alignment.append((None, seq2[j-1]))
                j -= 1
        elif i > 0:
            alignment.append((seq1[i-1], None))
            i -= 1
        else:
            alignment.append((None, seq2[j-1]))
            j -= 1

    alignment.reverse()
    return alignment


def score_pronunciation(user_phonemes: List[str], reference_phonemes: List[str]) -> dict:
    """
    Compare user phoneme sequence to reference and compute GOP-style score.
    Returns per-phoneme analysis and overall score.
    """
    if not reference_phonemes:
        return {
            "overall_score": 0.0,
            "errors": [],
            "user_phonemes": user_phonemes,
            "reference_phonemes": reference_phonemes,
            "alignment": [],
            "missing": [],
            "extra": [],
        }

    if not user_phonemes:
        return {
            "overall_score": 0.0,
            "errors": [{"position": i, "expected": p, "produced": None, "type": "missing"}
                       for i, p in enumerate(reference_phonemes)],
            "user_phonemes": user_phonemes,
            "reference_phonemes": reference_phonemes,
            "alignment": [],
            "missing": reference_phonemes,
            "extra": [],
        }

    alignment = align_sequences(user_phonemes, reference_phonemes)

    errors = []
    missing = []
    extra = []
    matches = 0
    total_ref = len(reference_phonemes)

    for idx, (user_p, ref_p) in enumerate(alignment):
        if user_p is None and ref_p is not None:
            missing.append(ref_p)
            errors.append({"position": idx, "expected": ref_p, "produced": None, "type": "deletion"})
        elif user_p is not None and ref_p is None:
            extra.append(user_p)
            errors.append({"position": idx, "expected": None, "produced": user_p, "type": "insertion"})
        elif user_p != ref_p:
            errors.append({"position": idx, "expected": ref_p, "produced": user_p, "type": "substitution"})
        else:
            matches += 1

    # Score = proportion of reference phonemes correctly produced
    score = (matches / total_ref) * 100 if total_ref > 0 else 0.0

    # Penalty for extra phonemes
    if extra:
        penalty = min(10, len(extra) * 2)
        score = max(0, score - penalty)

    return {
        "overall_score": round(score, 1),
        "errors": errors,
        "user_phonemes": user_phonemes,
        "reference_phonemes": reference_phonemes,
        "alignment": [{"user": u, "ref": r} for u, r in alignment],
        "missing": missing,
        "extra": extra,
        "match_count": matches,
        "total_reference": total_ref,
    }


# ──────────────────────────────────────────────
# Phoneme error taxonomy (Phase 7)
# ──────────────────────────────────────────────

# Modern Greek phoneme → error class mapping.  The classes let us say "you're
# consistently struggling with fricatives" instead of just "low score".
PHONEME_CLASSES: dict[str, str] = {
    # Vowels
    "a": "vowels", "e": "vowels", "i": "vowels", "o": "vowels", "u": "vowels",
    "ɛ": "vowels", "ɔ": "vowels",
    # Stops
    "p": "stops", "t": "stops", "k": "stops",
    "b": "stops", "d": "stops", "ɡ": "stops", "g": "stops",
    # Fricatives (θ and ð are notorious for English speakers)
    "f": "fricatives", "θ": "fricatives", "x": "fricatives",
    "ð": "fricatives", "ɣ": "fricatives",
    "v": "fricatives", "s": "fricatives", "z": "fricatives",
    "ç": "fricatives", "ʝ": "fricatives",
    # Nasals
    "m": "nasals", "n": "nasals", "ɲ": "nasals",
    # Liquids
    "l": "liquids", "r": "liquids", "ɾ": "liquids",
    # Affricates / clusters
    "ts": "clusters", "dz": "clusters",
    "ps": "clusters", "ks": "clusters",
}

# Greek spelling confusion groups (ι/η/υ/ει/οι all map to /i/ in Modern Greek).
# These are *orthographic* errors, not phonological — but they show up in
# dictation and are worth tracking separately.
GREEK_SPELLING_CONFUSIONS: dict[str, str] = {
    "i": "i_spelling", "ι": "i_spelling",
    "η": "i_spelling", "υ": "i_spelling",
    "ει": "i_spelling", "οι": "i_spelling", "υι": "i_spelling",
    "ο": "o_spelling", "ω": "o_spelling",
    "ε": "e_spelling", "αι": "e_spelling",
}

CLASS_THRESHOLD = 5    # fire a diagnostic when a class has this many errors
CLASS_WINDOW = 20      # look at the most recent N attempts


def classify_phoneme(phoneme: str) -> str:
    """Map a phoneme to its error class (vowels / stops / fricatives / …)."""
    return PHONEME_CLASSES.get(str(phoneme or "").strip().lower(), "other")


def classify_spelling(grapheme: str) -> str:
    """Map a grapheme to its spelling confusion class (i_spelling / o_spelling / …)."""
    return GREEK_SPELLING_CONFUSIONS.get(str(grapheme or "").strip().lower(), "other")


def error_class_summary(errors: list[dict]) -> dict[str, int]:
    """Tally phoneme errors by class and return {class_name: count}."""
    tally: dict[str, int] = {}
    for e in (errors or []):
        produced = str(e.get("produced") or "")
        expected = str(e.get("expected") or "")
        for p in {produced, expected}:
            if p:
                cls = classify_phoneme(p)
                tally[cls] = tally.get(cls, 0) + 1
    return dict(sorted(tally.items(), key=lambda x: -x[1]))


def diagnostic(errors: list[dict], recent_history: list[dict] | None = None) -> dict:
    """Check if any phoneme class has crossed the threshold for a targeted
    diagnostic.  Returns ``{class_name: {count, message, minimal_pairs}}``
    for classes that need attention."""
    history = list(recent_history or [])[-CLASS_WINDOW:]
    all_errors = list(errors or [])
    for hist_entry in history:
        all_errors.extend(hist_entry.get("errors") or [])

    summary = error_class_summary(all_errors)
    diagnostics: dict = {}

    # Source minimal pairs from the curated library (pipeline.minimal_pairs)
    # instead of inline stubs, so every pair is a real Greek word.
    from pipeline import minimal_pairs as _mp

    for cls, count in summary.items():
        if count >= CLASS_THRESHOLD:
            msg = f"You've had {count} errors in the {cls} class. " + _mp.class_hint(cls)
            diagnostics[cls] = {
                "count": count,
                "message": msg,
                "minimal_pairs": _mp.pairs_for_class(cls),
            }

    return diagnostics
