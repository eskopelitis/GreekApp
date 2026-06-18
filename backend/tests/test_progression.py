"""Phase F — progression controller foundation tests."""

from __future__ import annotations

import database
from config import settings
from pipeline import progression


def _init_tmp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "progression_test.db"))
    database.init_db()


def test_next_action_is_total_on_empty_state(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    action = progression.next_action()
    assert action["kind"] in {"new_node", "stretch"}
    assert action["target_difficulty"] is not None


def test_repair_action_takes_priority(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    database.update_concept_mastery("vocabulary.food", "vocabulary", 30)
    database.record_mistake(
        "default",
        None,
        "grammar.articles",
        "speaking",
        "article_case",
        expected_form="έναν καφέ",
        actual_form="έναν καφές",
        severity=1.0,
    )
    action = progression.next_action()
    assert action["kind"] == "blocking_repair"
    assert action["concept_tag"] == "grammar.articles"


def test_need_action_precedes_new_node_when_no_repair_or_due(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    database.update_concept_mastery("pronunciation.stress", "pronunciation", 30, is_production=False)
    action = progression.next_action()
    assert action["kind"] == "target_weak"
    assert action["concept_tag"] == "pronunciation.stress"


def test_mastery_frontier_summarizes_known_rows(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    database.update_concept_mastery("vocabulary.food", "vocabulary", 95)
    database.update_concept_mastery("grammar.articles", "speaking", 40, is_production=True)
    f = progression.mastery_frontier()
    assert 0.0 < f["frontier"] <= 1.0
    assert f["items"] == 2
    assert f["production_ready"] == 1


def test_lesson_slots_include_assessment_and_stretch():
    action = {"kind": "target_weak", "concept_tag": "grammar.articles", "dimension": "speaking"}
    slots = progression.lesson_slots(size=8, action=action)
    names = [s["slot"] for s in slots]
    assert names.count("assessment") == 1
    assert names.count("stretch") == 1
    assert "core" in names
