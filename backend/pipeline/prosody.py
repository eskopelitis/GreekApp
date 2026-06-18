"""Reference Greek stress/prosody helpers.

Phase 2a of the pronunciation coach upgrade: expose the *reference* stress
target reliably before attempting audio pitch/energy detection. Greek lexical
stress can change meaning (``πότε`` vs ``ποτέ``), so even this written/reference
profile is useful feedback and a stable contract for the frontend.
"""
from __future__ import annotations

import re
import unicodedata

GREEK_WORD = re.compile(r"[Α-Ωα-ωΆΈΉΊΌΎΏάέήίόύώϊΐϋΰ]+")
VOWELS = set("αεηιουωΑΕΗΙΟΥΩάέήίόύώΆΈΉΊΌΎΏϊΐϋΰΪΫ")
VOWEL_DIGRAPHS = {"αι", "ει", "οι", "ου", "υι", "αυ", "ευ", "ηυ"}
COMBINING_STRESS = {"\u0301"}


def strip_accents(text: str) -> str:
    """Remove Greek tonos/diaeresis marks, preserving base letters."""
    decomposed = unicodedata.normalize("NFD", str(text or ""))
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def has_stress(ch: str) -> bool:
    return any(mark in COMBINING_STRESS for mark in unicodedata.normalize("NFD", ch))


def _vowel_nuclei(word: str) -> list[tuple[int, int]]:
    """Return character spans for vowel nuclei, merging common Greek digraphs."""
    spans: list[tuple[int, int]] = []
    i = 0
    while i < len(word):
        ch = word[i]
        if ch not in VOWELS:
            i += 1
            continue
        if i + 1 < len(word) and word[i + 1] in VOWELS:
            pair = strip_accents(word[i:i + 2]).lower()
            if pair in VOWEL_DIGRAPHS:
                spans.append((i, i + 2))
                i += 2
                continue
        spans.append((i, i + 1))
        i += 1
    return spans


def _syllables(word: str, nuclei: list[tuple[int, int]]) -> list[str]:
    if not nuclei:
        return [word] if word else []
    syllables: list[str] = []
    start = 0
    for idx, (_, end) in enumerate(nuclei):
        if idx == len(nuclei) - 1:
            syllables.append(word[start:])
            break
        next_start = nuclei[idx + 1][0]
        consonants_between = next_start - end
        boundary = end if consonants_between <= 1 else next_start - 1
        syllables.append(word[start:boundary])
        start = boundary
    return [s for s in syllables if s]


def word_stress(word: str) -> dict:
    """Return syllable/stress metadata for a single Greek word."""
    word = str(word or "").strip()
    nuclei = _vowel_nuclei(word)
    syllables = _syllables(word, nuclei)
    stressed_idx = None
    stress_marked = False
    for idx, (start, end) in enumerate(nuclei):
        if any(has_stress(ch) for ch in word[start:end]):
            stressed_idx = idx
            stress_marked = True
            break
    if stressed_idx is None and len(nuclei) == 1:
        stressed_idx = 0
    return {
        "word": word,
        "plain": strip_accents(word).lower(),
        "syllables": syllables,
        "syllable_count": len(syllables),
        "stressed_syllable": stressed_idx,
        "stress_marked": stress_marked,
    }


def stress_profile(text: str) -> dict:
    words = [m.group(0) for m in GREEK_WORD.finditer(str(text or ""))]
    analysed = [word_stress(w) for w in words]
    marked = [w for w in analysed if w["stress_marked"]]
    return {
        "text": str(text or ""),
        "words": analysed,
        "has_marked_stress": bool(marked),
    }


# ──────────────────────────────────────────────
# Phase 2b: detect the learner's *actual* spoken stress from audio.
# Greek lexical stress is carried mostly by intensity + duration, so an
# energy-envelope syllable-nucleus analysis is a reasonable (model-free) detector.
# ──────────────────────────────────────────────

def detect_audio_stress(samples, sr: int) -> dict:
    """Find which syllable nucleus the speaker stressed, from the energy envelope.

    Returns ``{detected, syllable_count, stressed_index, position_ratio,
    confidence, nuclei}``. ``detected`` is False when there isn't enough voiced
    audio to judge.
    """
    import numpy as np

    samples = np.asarray(samples, dtype=np.float32)
    if samples.size == 0 or sr <= 0:
        return {"detected": False}

    win = max(1, int(0.025 * sr))
    hop = max(1, int(0.010 * sr))
    n_frames = 1 + max(0, (samples.size - win) // hop)
    if n_frames < 3:
        return {"detected": False}

    energy = np.empty(n_frames, dtype=np.float32)
    for i in range(n_frames):
        frame = samples[i * hop: i * hop + win]
        energy[i] = float(np.sqrt(np.mean(np.square(frame)))) if frame.size else 0.0

    peak = float(energy.max())
    if peak <= 1e-6:
        return {"detected": False}
    db = 20.0 * np.log10(np.maximum(energy, 1e-9) / peak)  # 0 dB at the loudest frame
    voiced = db > -25.0

    # Contiguous voiced runs = syllable nuclei; merge runs split by a <30 ms dip.
    nuclei: list[tuple[int, int]] = []
    i = 0
    while i < n_frames:
        if voiced[i]:
            j = i
            while j < n_frames and voiced[j]:
                j += 1
            nuclei.append((i, j))
            i = j
        else:
            i += 1
    merged: list[list[int]] = []
    for start, end in nuclei:
        if merged and start - merged[-1][1] < 3:
            merged[-1][1] = end
        else:
            merged.append([start, end])
    if not merged:
        return {"detected": False}

    prominences = []
    for start, end in merged:
        seg = energy[start:end]
        prominences.append(float(np.mean(seg)) * (end - start))  # intensity x duration
    prominences_arr = np.asarray(prominences, dtype=np.float32)
    dominant = int(np.argmax(prominences_arr))

    first_start = merged[0][0]
    last_end = merged[-1][1]
    span = max(1, last_end - first_start)
    dom_center = (merged[dominant][0] + merged[dominant][1]) / 2.0
    position_ratio = float((dom_center - first_start) / span)

    total = float(prominences_arr.sum()) or 1.0
    share = float(prominences_arr[dominant]) / total
    # Confidence: how much the dominant nucleus stands out from the rest.
    others = float(np.sort(prominences_arr)[-2]) if len(prominences_arr) > 1 else 0.0
    contrast = 1.0 - (others / (prominences_arr[dominant] or 1.0))
    confidence = round(min(1.0, 0.5 * share * len(prominences_arr) + 0.5 * max(0.0, contrast)), 3)

    return {
        "detected": True,
        "syllable_count": len(merged),
        "stressed_index": dominant,
        "position_ratio": round(position_ratio, 3),
        "confidence": confidence,
        "nuclei": [{"start_frame": s, "end_frame": e} for s, e in merged],
    }


def audio_stress_from_wav(wav_path: str) -> dict:
    """Read a WAV and detect spoken stress. Fails closed (``detected: False``)."""
    try:
        from pipeline.audio_quality import read_wav_mono
        samples, sr = read_wav_mono(wav_path)
    except Exception:
        return {"detected": False}
    return detect_audio_stress(samples, sr)


def _syllabify_emphasis(word_meta: dict, stressed_index) -> str:
    """Render a word as κα-λη-ΜΕ-ρα with the stressed syllable upper-cased."""
    sylls = word_meta.get("syllables") or []
    if not sylls:
        return word_meta.get("word", "")
    out = []
    for idx, syl in enumerate(sylls):
        out.append(syl.upper() if idx == stressed_index else syl)
    return "-".join(out)


def _compare_audio_stress(reference: dict, audio: dict) -> dict:
    """Compare detected spoken stress to the reference word's stress."""
    ref_words = reference.get("words") or []
    ref0 = ref_words[0] if ref_words else None
    result = {"available": bool(ref0), "matches": None, "message": ""}
    if not ref0 or ref0.get("stressed_syllable") is None or not audio.get("detected"):
        if ref0:
            result["message"] = "I couldn't clearly read your stress this time — try again, a touch louder on the strong syllable."
        return result

    ref_idx = ref0["stressed_syllable"]
    ref_count = max(1, ref0.get("syllable_count") or 1)
    target = _syllabify_emphasis(ref0, ref_idx)

    if audio["syllable_count"] == ref_count:
        matches = audio["stressed_index"] == ref_idx
        result["matches"] = matches
        if matches:
            result["message"] = f"Your stress matched the reference — strong on “{target}”."
        else:
            result["message"] = (
                f"You stressed syllable {audio['stressed_index'] + 1}, but the strong "
                f"syllable is {ref_idx + 1}: say “{target}”."
            )
        return result

    # Syllable counts disagree (over/under-segmentation): compare position.
    ref_ratio = ref_idx / max(1, ref_count - 1) if ref_count > 1 else 0.0
    delta = audio["position_ratio"] - ref_ratio
    if abs(delta) <= 0.2:
        result["matches"] = True
        result["message"] = f"Your stress was about right — keep it strong on “{target}”."
    else:
        where = "too late" if delta > 0 else "too early"
        result["matches"] = False
        result["message"] = f"Your stress landed {where}. Aim for “{target}”."
    return result


def stress_coach(reference_text: str, learner_text: str = "", wav_path: str | None = None) -> dict:
    """Build the API-facing stress-coach payload.

    ``learner_text`` is optional ASR/typed text. When ``wav_path`` is given, the
    learner's *actual* spoken stress is detected from the audio (Phase 2b) and
    compared to the reference under ``audio_stress``.
    """
    reference = stress_profile(reference_text)
    learner = stress_profile(learner_text) if learner_text else None
    messages: list[str] = []
    if reference["has_marked_stress"]:
        messages.append("Reference stress is marked by Greek tonos; place the emphasis on the highlighted syllable.")
    else:
        messages.append("No written stress mark is available for this item; use the reference audio as the stress target.")
    if learner and learner["has_marked_stress"]:
        ref_words = reference["words"]
        learner_words = learner["words"]
        for idx, ref in enumerate(ref_words[:len(learner_words)]):
            got = learner_words[idx]
            if ref["plain"] == got["plain"] and ref["stressed_syllable"] != got["stressed_syllable"]:
                messages.append(f"Stress changes meaning here: {ref['word']} is not {got['word']}.")
                break

    audio_stress = None
    audio_detected = False
    if wav_path:
        detected = audio_stress_from_wav(wav_path)
        comparison = _compare_audio_stress(reference, detected)
        audio_stress = {**detected, **comparison}
        audio_detected = bool(detected.get("detected"))
        if comparison.get("message"):
            messages.append(comparison["message"])

    return {
        "available": bool(reference["words"]),
        "audio_stress_detected": audio_detected,
        "audio_stress": audio_stress,
        "reference": reference,
        "learner": learner,
        "messages": messages,
    }
