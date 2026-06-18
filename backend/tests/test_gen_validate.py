"""Phase G — generation validator tests."""

from __future__ import annotations

import database
from config import settings
from pipeline import dedup, gen_validate


def _init_tmp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "gen_validate_test.db"))
    database.init_db()


def test_validator_accepts_well_formed_exercise(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    result = gen_validate.validate_lesson([
        {"type": "choose_meaning", "prompt": "γεια", "answer": "hello", "choices": ["hello", "water"]}
    ], lesson_id="L1", concept_tag="a1.greetings")

    assert result.ok
    assert result.exercises[0]["fp_exact"]
    assert result.exercises[0]["schema_version"] == gen_validate.SCHEMA_VERSION


def test_validator_rejects_missing_answer_and_bad_choices(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    result = gen_validate.validate_lesson([
        {"type": "choose_meaning", "prompt": "γεια", "choices": ["hello", "water"]},
        {"type": "choose_word", "prompt": "hello", "answer": "γεια", "choices": ["νερό", "καφές"]},
    ], lesson_id="L1", concept_tag="a1.greetings")

    assert not result.ok
    joined = "\n".join(result.errors)
    assert "missing answer" in joined
    assert "answer must appear" in joined


def test_validator_rejects_cross_lesson_duplicate(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    ex = {"type": "choose_meaning", "prompt": "νερό", "answer": "water", "choices": ["water", "coffee"]}
    annotated = dedup.annotate_exercise(ex, concept_tag="a1.water", lesson_id="L1")
    dedup.record_served_exercises([annotated], lesson_id="L1", concept_tag="a1.water")

    same_lesson = gen_validate.validate_lesson([ex], lesson_id="L1", concept_tag="a1.water")
    other_lesson = gen_validate.validate_lesson([ex], lesson_id="L2", concept_tag="a1.water")

    assert same_lesson.ok
    assert not other_lesson.ok
    assert "duplicate exact fingerprint" in "\n".join(other_lesson.errors)


def test_validator_rejects_off_band_difficulty(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    hard = {
        "type": "dictation",
        "prompt": "Άκου και γράψε",
        "answer": "Θέλω έναν ελληνικό καφέ και λίγο νερό.",
    }
    result = gen_validate.validate_lesson([hard], lesson_id="L1", concept_tag="a1.dictation", target_b=-1.2, tolerance=0.2)
    assert not result.ok
    assert "outside target band" in "\n".join(result.errors)


def test_validate_or_fallback_returns_safe_item_on_failure(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    result = gen_validate.validate_or_fallback([
        {"type": "choose_meaning", "prompt": "broken"}
    ], lesson_id="L1", concept_tag="a1.fallback")

    assert not result["ok"]
    assert result["exercises"]
    assert result["exercises"][0]["type"] == "choose_meaning"
    assert result["exercises"][0]["fp_exact"]
