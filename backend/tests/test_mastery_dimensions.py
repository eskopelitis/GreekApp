import sqlite3

import pytest

import database
from config import settings
from pipeline import curriculum_engine


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "mastery_dimensions.db"))
    database.init_db()
    return str(tmp_path)


def test_record_attempt_updates_dimension_mastery_and_aggregate(temp_db):
    result = curriculum_engine.record_attempt({
        "concept_tag": "a1.vocabulary.greetings",
        "concept_title": "Greetings",
        "level": "A1",
        "section_key": "vocabulary",
        "skill_type": "vocabulary",
        "dimension": "vocabulary_mastery",
        "source": "learn",
        "source_id": "A1-U01-1",
        "score": 90,
        "is_production": True,
    })

    assert result["dimension"] == "vocabulary"
    conn = sqlite3.connect(settings.database_path)
    attempt = conn.execute(
        "SELECT dimension, source, source_id, fsrs_state_before, fsrs_state_after FROM curriculum_attempts"
    ).fetchone()
    mastery = conn.execute(
        "SELECT concept_tag, dimension, attempts, production_attempts, last_score FROM concept_mastery"
    ).fetchone()
    progress = conn.execute(
        "SELECT concept_tag, mastery_score FROM concept_progress"
    ).fetchone()
    conn.close()

    assert attempt[0:3] == ("vocabulary", "learn", "A1-U01-1")
    assert attempt[3] == "{}"
    assert "stability" in attempt[4]
    assert mastery == ("a1.vocabulary.greetings", "vocabulary", 1, 1, 90.0)
    assert progress == ("a1.vocabulary.greetings", 90.0)


def test_concept_graduation_requires_attempts_stability_production_and_recency(temp_db):
    tag = "a1.vocabulary.greetings"

    for score in (90, 92):
        curriculum_engine.record_attempt({
            "concept_tag": tag,
            "section_key": "vocabulary",
            "skill_type": "vocabulary",
            "dimension": "vocabulary",
            "score": score,
        })

    blocked = curriculum_engine.concept_graduation_status(tag, "vocabulary")
    assert blocked["eligible"] is False
    assert any("production" in item for item in blocked["missing_requirements"])

    curriculum_engine.record_attempt({
        "concept_tag": tag,
        "section_key": "vocabulary",
        "skill_type": "vocabulary",
        "dimension": "vocabulary",
        "score": 95,
        "is_production": True,
    })

    ready = curriculum_engine.concept_graduation_status(tag, "vocabulary")
    assert ready["eligible"] is True
    assert ready["dimensions"]["vocabulary"]["attempts"] == 3
    assert ready["dimensions"]["vocabulary"]["production_attempts"] == 1


def test_strong_production_attempt_resolves_unresolved_mistakes(temp_db):
    tag = "a1.grammar.accusative-article"
    database.record_mistake(
        user_id="default",
        attempt_id=None,
        concept_tag=tag,
        dimension="grammar",
        error_type="case",
        expected_form="το αεροδρόμιο",
        actual_form="ο αεροδρόμιο",
        severity=0.8,
    )

    result = curriculum_engine.record_attempt({
        "concept_tag": tag,
        "section_key": "grammar",
        "skill_type": "grammar",
        "dimension": "grammar",
        "source": "repair",
        "score": 91,
        "is_production": True,
    })

    assert result["resolved_mistakes"] == 1
    assert database.mistakes_by_concept(tag) == []


def test_receptive_attempt_does_not_resolve_mistakes(temp_db):
    tag = "a1.grammar.accusative-article"
    database.record_mistake(
        user_id="default",
        attempt_id=None,
        concept_tag=tag,
        dimension="grammar",
        error_type="case",
        expected_form="το αεροδρόμιο",
        actual_form="ο αεροδρόμιο",
        severity=0.8,
    )

    result = curriculum_engine.record_attempt({
        "concept_tag": tag,
        "section_key": "grammar",
        "skill_type": "grammar",
        "dimension": "grammar",
        "source": "repair",
        "score": 94,
        "is_production": False,
    })

    assert result["resolved_mistakes"] == 0
    assert len(database.mistakes_by_concept(tag)) == 1
