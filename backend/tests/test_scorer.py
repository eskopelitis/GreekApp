"""Unit tests for the phoneme alignment + GOP-style scorer.

These cover the pure-logic core of the pronunciation analysis pipeline:
Needleman-Wunsch alignment and the scoring/error-classification on top of it.
No ML, audio, or network dependencies are required.
"""
import pytest

from pipeline.scorer import align_sequences, score_pronunciation


# ──────────────────────────────────────────────
# align_sequences (Needleman-Wunsch)
# ──────────────────────────────────────────────

def test_align_identical_sequences():
    seq = ["k", "a", "l", "i"]
    alignment = align_sequences(seq, list(seq))
    assert alignment == [("k", "k"), ("a", "a"), ("l", "l"), ("i", "i")]


def test_align_substitution():
    # 't' vs 'd' in the middle — a single substitution, no gaps.
    alignment = align_sequences(["k", "t", "a"], ["k", "d", "a"])
    assert alignment == [("k", "k"), ("t", "d"), ("a", "a")]


def test_align_deletion_user_missing_phoneme():
    # User dropped the final 'a'; ref has it -> (None, 'a') gap.
    alignment = align_sequences(["k", "l"], ["k", "l", "a"])
    assert ("k", "k") in alignment
    assert ("l", "l") in alignment
    assert (None, "a") in alignment


def test_align_insertion_user_extra_phoneme():
    # User added an extra 'x'; ref doesn't have it -> ('x', None) gap.
    alignment = align_sequences(["k", "x", "l"], ["k", "l"])
    assert ("x", None) in alignment


def test_align_empty_user():
    alignment = align_sequences([], ["k", "a"])
    assert alignment == [(None, "k"), (None, "a")]


def test_align_empty_reference():
    alignment = align_sequences(["k", "a"], [])
    assert alignment == [("k", None), ("a", None)]


def test_align_both_empty():
    assert align_sequences([], []) == []


def test_align_preserves_reference_order():
    # Every ref phoneme must appear exactly once in the alignment, in order.
    ref = ["m", "e", "r", "a"]
    alignment = align_sequences(["m", "e", "r", "a"], ref)
    ref_side = [r for (_, r) in alignment if r is not None]
    assert ref_side == ref


# ──────────────────────────────────────────────
# score_pronunciation
# ──────────────────────────────────────────────

def test_perfect_score():
    ref = ["k", "a", "l", "i", "m", "e", "r", "a"]
    result = score_pronunciation(list(ref), ref)
    assert result["overall_score"] == 100.0
    assert result["errors"] == []
    assert result["missing"] == []
    assert result["extra"] == []
    assert result["match_count"] == len(ref)
    assert result["total_reference"] == len(ref)


def test_empty_reference_returns_zero():
    result = score_pronunciation(["k", "a"], [])
    assert result["overall_score"] == 0.0
    assert result["errors"] == []
    assert result["alignment"] == []


def test_empty_user_marks_all_missing():
    ref = ["k", "a", "l"]
    result = score_pronunciation([], ref)
    assert result["overall_score"] == 0.0
    assert result["missing"] == ref
    assert len(result["errors"]) == len(ref)
    assert all(e["type"] == "missing" for e in result["errors"])
    assert all(e["produced"] is None for e in result["errors"])


def test_half_correct_score():
    # 2 of 4 reference phonemes correct -> 50%.
    result = score_pronunciation(["k", "x", "l", "y"], ["k", "a", "l", "i"])
    assert result["overall_score"] == 50.0
    assert result["match_count"] == 2
    assert result["total_reference"] == 4


def test_substitution_is_classified():
    result = score_pronunciation(["k", "d", "a"], ["k", "t", "a"])
    subs = [e for e in result["errors"] if e["type"] == "substitution"]
    assert len(subs) == 1
    assert subs[0]["expected"] == "t"
    assert subs[0]["produced"] == "d"


def test_deletion_is_classified():
    # User omits the trailing 'a'.
    result = score_pronunciation(["k", "l"], ["k", "l", "a"])
    deletions = [e for e in result["errors"] if e["type"] == "deletion"]
    assert len(deletions) == 1
    assert deletions[0]["expected"] == "a"
    assert deletions[0]["produced"] is None
    assert "a" in result["missing"]


def test_insertion_applies_penalty():
    # All 2 ref phonemes correct (would be 100) but one extra phoneme inserted.
    # Penalty = min(10, n_extra*2) = 2 -> 98.
    result = score_pronunciation(["k", "x", "a"], ["k", "a"])
    assert "x" in result["extra"]
    insertions = [e for e in result["errors"] if e["type"] == "insertion"]
    assert len(insertions) == 1
    assert result["overall_score"] == 98.0


def test_insertion_penalty_is_capped_at_10():
    # Many extra phonemes -> penalty capped at 10, score never negative.
    user = ["k", "a"] + ["z"] * 20
    result = score_pronunciation(user, ["k", "a"])
    # 100 - capped 10 = 90.
    assert result["overall_score"] == 90.0


def test_score_never_negative():
    result = score_pronunciation(["z"] * 10, ["k", "a"])
    assert result["overall_score"] >= 0.0


def test_alignment_serialized_as_dicts():
    result = score_pronunciation(["k", "a"], ["k", "a"])
    assert result["alignment"] == [{"user": "k", "ref": "k"}, {"user": "a", "ref": "a"}]


def test_score_is_rounded_to_one_decimal():
    # 1 of 3 correct -> 33.333... -> rounded to 33.3.
    result = score_pronunciation(["k", "x", "y"], ["k", "a", "b"])
    assert result["overall_score"] == 33.3
