"""Live wiring for adaptive progression foundations."""

from __future__ import annotations

from fastapi.testclient import TestClient

import database
import main
from config import settings


def _client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "adaptive_wiring_test.db"))
    database.init_db()
    try:
        from pipeline import learner_state
        learner_state._SNAPSHOT = None
    except Exception:
        pass
    return TestClient(main.app)


def test_needs_and_progression_endpoints_surface_controller_state(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    database.update_concept_mastery("grammar.articles", "speaking", 35, is_production=False)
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

    needs = client.get("/api/learner/needs?limit=3").json()["needs"]
    assert needs
    assert needs[0]["concept_tag"] == "grammar.articles"
    assert needs[0]["dimension"] == "speaking"

    prog = client.get("/api/progression/next").json()
    assert prog["next_action"]["kind"] == "blocking_repair"
    assert prog["frontier"]["items"] >= 1
    assert prog["lesson_slots"]


def test_home_snapshot_includes_learning_needs_and_progression(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    database.update_concept_mastery("pronunciation.stress", "pronunciation", 45, is_production=False)

    home = client.get("/api/home").json()
    assert "learning_needs" in home
    assert "progression" in home
    assert home["progression"]["next_action"]["kind"] in {
        "target_weak",
        "new_node",
        "stretch",
        "fsrs_due",
        "blocking_repair",
    }


def test_learn_node_lesson_wires_validation_and_progression_metadata(tmp_path, monkeypatch):
    client = _client(tmp_path, monkeypatch)
    res = client.post("/api/learn/node/lesson", json={
        "node_key": "A1-U01-1",
        "unit_id": "A1-U01",
        "kind": "lesson",
        "caption": "Greetings",
    })
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["exercises"]
    assert body["generation_validation"]["version"]
    assert "progression_action" in body
    assert body["lesson_slots"]
    assert all(e.get("fp_exact") for e in body["exercises"])
    assert all(e.get("schema_version") for e in body["exercises"])
