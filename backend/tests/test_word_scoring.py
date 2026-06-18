"""Tests for word-level breakdown + readable phoneme drift labels."""
from pipeline.word_scoring import describe_error, phoneme_issues, word_scores, breakdown


def test_describe_vowel_drift():
    d = describe_error("e", "i", "substitution")
    assert d["issue"] == "vowel_drift"
    assert "/i/" in d["detail"] and "/e/" in d["detail"]


def test_describe_velar_series():
    d = describe_error("ɣ", "g", "substitution")
    assert d["issue"] == "velar_series"


def test_describe_dropped_and_added():
    assert describe_error("r", None, "deletion")["issue"] == "dropped"
    assert describe_error(None, "s", "insertion")["issue"] == "added"


def test_phoneme_issues_dedup_and_limit():
    errors = [
        {"expected": "e", "produced": "i", "type": "substitution"},
        {"expected": "e", "produced": "i", "type": "substitution"},  # dup
        {"expected": "r", "produced": None, "type": "deletion"},
    ]
    issues = phoneme_issues(errors, limit=5)
    assert len(issues) == 2  # duplicate collapsed


def test_word_scores_single_word():
    align = [{"user": "k", "ref": "k"}, {"user": "a", "ref": "a"}]
    out = word_scores("κα", align, lambda w: ["k", "a"])
    assert len(out) == 1
    assert out[0]["score"] == 100.0
    assert out[0]["status"] == "good"


def test_word_scores_two_words_split_cleanly():
    refs = {"καλη": ["k", "a", "l", "i"], "μερα": ["m", "e", "r", "a"]}
    align = [
        {"user": "k", "ref": "k"}, {"user": "a", "ref": "a"},
        {"user": "l", "ref": "l"}, {"user": "i", "ref": "i"},
        {"user": "m", "ref": "m"}, {"user": "e", "ref": "e"},
        {"user": "a", "ref": "r"},  # substitution in word 2
        {"user": "a", "ref": "a"},
    ]
    out = word_scores("καλη μερα", align, lambda w: refs[w])
    assert [w["text"] for w in out] == ["καλη", "μερα"]
    assert out[0]["score"] == 100.0
    assert out[1]["score"] == 75.0
    assert out[1]["status"] == "warn"
    assert any(i["issue"] for i in out[1]["issues"])


def test_word_scores_expose_per_word_phonemes():
    # Each word bucket carries its aligned {ref,user} pairs so the UI can
    # highlight the exact sounds that drifted inside the word.
    refs = {"καλη": ["k", "a", "l", "i"], "μερα": ["m", "e", "r", "a"]}
    align = [
        {"user": "k", "ref": "k"}, {"user": "a", "ref": "a"},
        {"user": "l", "ref": "l"}, {"user": "i", "ref": "i"},
        {"user": "m", "ref": "m"}, {"user": "e", "ref": "e"},
        {"user": "a", "ref": "r"}, {"user": "a", "ref": "a"},
    ]
    out = word_scores("καλη μερα", align, lambda w: refs[w])
    assert [p["ref"] for p in out[0]["phonemes"]] == ["k", "a", "l", "i"]
    # The drifted sound is visible at the phoneme level for word 2.
    bad = [p for p in out[1]["phonemes"] if p["ref"] != p["user"]]
    assert bad and bad[0] == {"ref": "r", "user": "a"}


def test_syllables_split_onset_maximal():
    # kalimera → ka·li·me·ra (intervocalic consonants open the next syllable).
    align = [
        {"user": "k", "ref": "k"}, {"user": "a", "ref": "a"},
        {"user": "l", "ref": "l"}, {"user": "i", "ref": "i"},
        {"user": "m", "ref": "m"}, {"user": "e", "ref": "e"},
        {"user": "r", "ref": "r"}, {"user": "a", "ref": "a"},
    ]
    out = word_scores("καλιμερα", align, lambda w: ["k", "a", "l", "i", "m", "e", "r", "a"])
    syl = out[0]["syllables"]
    assert [s["text"] for s in syl] == ["ka", "li", "me", "ra"]
    assert all(s["status"] == "good" for s in syl)


def test_syllable_flags_the_drifted_chunk():
    # Second syllable carries the bad sound, so only it drops below "good".
    align = [
        {"user": "k", "ref": "k"}, {"user": "a", "ref": "a"},
        {"user": "l", "ref": "l"}, {"user": "e", "ref": "i"},  # vowel drift in syl 2
    ]
    out = word_scores("καλι", align, lambda w: ["k", "a", "l", "i"])
    syl = out[0]["syllables"]
    assert [s["text"] for s in syl] == ["ka", "li"]
    assert syl[0]["status"] == "good"
    assert syl[1]["status"] == "weak"


def test_word_scores_falls_back_when_counts_disagree():
    # Per-word ref counts (1+1=2) don't match the 3 ref phonemes in alignment.
    align = [{"user": "a", "ref": "a"}, {"user": "b", "ref": "b"}, {"user": "c", "ref": "c"}]
    out = word_scores("α β", align, lambda w: ["x"])
    assert len(out) == 1  # single fallback bucket, no mis-attribution


def test_breakdown_shape():
    scoring = {
        "alignment": [{"user": "k", "ref": "k"}, {"user": "i", "ref": "e"}],
        "errors": [{"expected": "e", "produced": "i", "type": "substitution"}],
    }
    bd = breakdown("κε", scoring, lambda w: ["k", "e"])
    assert "word_scores" in bd and "phoneme_issues" in bd
    assert bd["phoneme_issues"][0]["issue"] == "vowel_drift"
