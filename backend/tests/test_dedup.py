"""Phase C — exact item identity and served-item registry."""

from __future__ import annotations

from fastapi.testclient import TestClient

import database
import main
from config import settings
from pipeline import dedup


def _init_tmp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "dedup_test.db"))
    database.init_db()


def test_exact_fingerprint_preserves_greek_stress():
    a = {"type": "choose_meaning", "prompt": "πότε", "answer": "when"}
    b = {"type": "choose_meaning", "prompt": "ποτέ", "answer": "never"}
    assert dedup.exact_fingerprint(a, concept_tag="pronunciation.stress") != dedup.exact_fingerprint(
        b,
        concept_tag="pronunciation.stress",
    )


def test_exact_fingerprint_is_choice_order_insensitive():
    a = {"type": "choose_meaning", "prompt": "νερό", "answer": "water", "choices": ["water", "coffee"]}
    b = {"type": "choose_meaning", "prompt": "νερό", "answer": "water", "choices": ["coffee", "water"]}
    assert dedup.exact_fingerprint(a, concept_tag="a1.vocab.water") == dedup.exact_fingerprint(
        b,
        concept_tag="a1.vocab.water",
    )


def test_served_registry_allows_same_lesson_but_blocks_other_lesson(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    ex = {"type": "choose_meaning", "prompt": "γεια", "answer": "hello", "choices": ["hello", "water"]}
    annotated = dedup.annotate_exercise(ex, concept_tag="a1.greetings", lesson_id="A1-U01-N001")

    assert dedup.is_novel(annotated, lesson_id="A1-U01-N001")
    assert dedup.record_served_exercises([annotated], lesson_id="A1-U01-N001") == 1
    assert dedup.is_novel(annotated["fp_exact"], lesson_id="A1-U01-N001")
    assert not dedup.is_novel(annotated["fp_exact"], lesson_id="A1-U02-N001")


def test_prepare_served_exercises_annotates_and_records_rows(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    exercises = [
        {"type": "learn", "greek": "γεια", "english": "hello"},
        {"type": "choose_meaning", "prompt": "γεια", "answer": "hello", "choices": ["hello", "water"]},
    ]
    out = dedup.prepare_served_exercises(
        exercises,
        concept_tag="a1.greetings",
        dimension="vocabulary",
        lesson_id="A1-U01-N001",
    )
    rows = database.list_served_items()

    assert len(out) == 2
    assert all(e.get("fp_exact") and e.get("item_fingerprint") for e in out)
    assert len(rows) == 2
    assert {r["concept_tag"] for r in rows} == {"a1.greetings"}
    assert {r["lesson_id"] for r in rows} == {"A1-U01-N001"}


def test_prepare_served_exercises_drops_exact_duplicates(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    exercises = [
        {"type": "choose_meaning", "prompt": "geia", "answer": "hello", "choices": ["hello", "water"]},
        {"type": "choose_meaning", "prompt": "geia", "answer": "hello", "choices": ["water", "hello"]},
    ]
    out = dedup.prepare_served_exercises(
        exercises,
        concept_tag="a1.greetings",
        dimension="vocabulary",
        lesson_id="A1-U01-N001",
    )
    rows = database.list_served_items()

    assert len(out) == 1
    assert len(rows) == 1


def test_prepare_served_exercises_tolerates_recording_failure(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("database is locked")

    monkeypatch.setattr(dedup, "record_served_items", boom)
    out = dedup.prepare_served_exercises(
        [{"type": "learn", "greek": "geia", "english": "hello"}],
        concept_tag="a1.greetings",
        dimension="vocabulary",
        lesson_id="A1-U01-N001",
    )

    assert len(out) == 1
    assert out[0]["fp_exact"]


def test_learn_node_lesson_response_includes_item_fingerprints(tmp_path, monkeypatch):
    _init_tmp_db(tmp_path, monkeypatch)
    client = TestClient(main.app)
    res = client.post("/api/learn/node/lesson", json={
        "node_key": "A1-U01-1",
        "unit_id": "A1-U01",
        "kind": "lesson",
        "caption": "Greetings",
    })

    assert res.status_code == 200
    exercises = res.json()["exercises"]
    assert exercises
    assert all(e.get("fp_exact") for e in exercises)
    assert database.list_served_items()
