"""Phase E — concept-level need-vector tests."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import database
from config import settings
from pipeline import need


def _init_tmp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "need_test.db"))
    database.init_db()


def test_retrievability_decays_with_elapsed_time():
    now = datetime.now(timezone.utc)
    recent = (now - timedelta(days=1)).isoformat()
    old = (now - timedelta(days=20)).isoformat()
    assert need.retrievability(5.0, recent, now=now) > need.retrievability(5.0, old, now=now)


def test_score_need_prioritizes_production_shallowness_and_mistakes():
    shallow = need.score_need(
        concept_tag="grammar.articles",
        dimension="speaking",
        stability=10,
        attempts=5,
        production_attempts=0,
        mistake_pressure=1.0,
    )
    stable = need.score_need(
        concept_tag="grammar.articles",
        dimension="speaking",
        stability=10,
        attempts=5,
        production_attempts=5,
        mistake_pressure=0.0,
    )
    assert shallow.score > stable.score
    assert shallow.terms["shallowness"] == 1.0
    assert shallow.terms["untaught"] == 1.0


def test_ranked_needs_uses_mastery_and_unresolved_mistakes(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    database.update_concept_mastery("grammar.articles", "speaking", 90, is_production=False)
    database.update_concept_mastery("vocabulary.food", "vocabulary", 95, is_production=False)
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

    ranked = need.ranked_needs(limit=5)
    assert ranked
    assert ranked[0]["concept_tag"] == "grammar.articles"
    assert ranked[0]["dimension"] == "speaking"
    assert ranked[0]["terms"]["error_pressure"] > 0


def test_attempt_rows_seed_need_when_no_mastery_row_exists(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    database.record_exercise_attempts([
        {
            "concept_tag": "pronunciation.stress",
            "exercise_type": "choose_meaning",
            "prompt": "πότε",
            "answer": "when",
            "score": 100,
            "correct": True,
            "mastery_dimension": "pronunciation_mastery",
        }
    ], source="learn", node_key="A1-U03-N003", concept_tag="pronunciation.stress")

    ranked = need.ranked_needs(limit=5)
    tags = {(r["concept_tag"], r["dimension"]) for r in ranked}
    assert ("pronunciation.stress", "pronunciation") in tags
