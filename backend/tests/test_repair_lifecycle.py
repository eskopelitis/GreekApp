"""Phase G — mistake intake and resolve-on-production lifecycle."""

from __future__ import annotations

import database
from config import settings
from pipeline import curriculum_engine


def _init_tmp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "repair_lifecycle_test.db"))
    database.init_db()


def test_record_attempt_writes_structured_mistakes_then_resolves_on_production(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    first = curriculum_engine.record_attempt({
        "concept_tag": "grammar.articles",
        "section_key": "grammar",
        "dimension": "speaking",
        "skill_type": "speaking",
        "score": 45,
        "mistakes": [
            {
                "error_type": "article_case",
                "expected_form": "έναν καφέ",
                "actual_form": "έναν καφές",
                "severity": 1.0,
            }
        ],
    })
    unresolved = database.unresolved_mistakes()
    assert first["recorded_mistakes"] == 1
    assert len(unresolved) == 1
    assert unresolved[0]["concept_tag"] == "grammar.articles"

    second = curriculum_engine.record_attempt({
        "concept_tag": "grammar.articles",
        "section_key": "grammar",
        "dimension": "speaking",
        "skill_type": "speaking",
        "score": 92,
        "is_production": True,
    })
    assert second["resolved_mistakes"] == 1
    assert database.unresolved_mistakes() == []
