"""Phase D — ability estimate + difficulty/ZPD foundations."""

from __future__ import annotations

import database
from config import settings
from pipeline import ability, difficulty


def _init_tmp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "ability_test.db"))
    database.init_db()


def test_target_difficulty_gets_harder_as_ability_rises():
    low = difficulty.target_difficulty(-0.5)
    mid = difficulty.target_difficulty(0.0)
    high = difficulty.target_difficulty(0.7)
    assert low < mid < high


def test_slot_targets_order_warmup_core_stretch():
    theta = 0.4
    assert difficulty.slot_target(theta, "warmup") < difficulty.slot_target(theta, "core")
    assert difficulty.slot_target(theta, "core") < difficulty.slot_target(theta, "stretch")
    assert difficulty.slot_target(theta, "assessment") >= 0.75


def test_exercise_difficulty_reflects_type_and_length():
    easy = {"type": "choose_meaning", "prompt": "νερό", "answer": "water", "choices": ["water", "coffee"]}
    hard = {
        "type": "dictation",
        "prompt": "Άκου και γράψε",
        "answer": "Θέλω έναν ελληνικό καφέ και λίγο νερό.",
        "audio": True,
    }
    assert difficulty.estimate_exercise_difficulty(hard) > difficulty.estimate_exercise_difficulty(easy)


def test_ability_theta_rises_with_success_and_falls_with_misses():
    theta = 0.0
    after_success = ability.update_theta(theta, 100, item_difficulty=0.0)
    after_miss = ability.update_theta(theta, 0, item_difficulty=0.0)
    assert after_success > theta
    assert after_miss < theta


def test_estimate_from_attempts_replays_scores_into_targets():
    rows = [
        {"exercise_type": "choose_meaning", "score": 100, "prompt": "γεια", "correct_answer": "hello"},
        {"exercise_type": "choose_meaning", "score": 100, "prompt": "νερό", "correct_answer": "water"},
        {"exercise_type": "speak", "score": 85, "greek": "καλημέρα"},
    ]
    est = ability.estimate_from_attempts(rows, concept_tag="a1.greetings", dimension="vocabulary")
    assert est.theta > 0
    assert est.attempts == 3
    assert est.target_warmup < est.target_core < est.target_stretch


def test_estimate_reads_existing_attempt_ledgers(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    database.record_exercise_attempts([
        {
            "concept_tag": "a1.greetings",
            "exercise_type": "choose_meaning",
            "prompt": "γεια",
            "answer": "hello",
            "score": 100,
            "correct": True,
            "mastery_dimension": "vocabulary_mastery",
        },
        {
            "concept_tag": "a1.greetings",
            "exercise_type": "choose_meaning",
            "prompt": "νερό",
            "answer": "water",
            "score": 0,
            "correct": False,
            "mastery_dimension": "vocabulary_mastery",
        },
    ], source="learn", node_key="A1-U01-N001", concept_tag="a1.greetings")

    est = ability.estimate("a1.greetings", "vocabulary")
    assert est.attempts == 2
    assert est.avg_score == 50.0
    assert est.target_warmup < est.target_stretch
