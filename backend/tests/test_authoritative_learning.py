"""Backend-authoritative learning contracts (the "what the UI says" vs "what the
backend can prove" boundary). Covers per-exercise evidence, server-side re-grading
+ the mastery gate, the authoritative completion endpoint, the path/unlock graph,
and backend-owned CEFR writes for pronunciation analysis."""
import io

import pytest
from fastapi.testclient import TestClient

import database
import main
from config import settings
from pipeline import grading


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "auth_test.db"))
    database.init_db()
    return TestClient(main.app)


# ── database: durable per-exercise evidence ───────────────────────────────────
def test_exercise_attempts_persist_and_surface_weak_words(client):
    n = database.record_exercise_attempts([
        {"type": "choose_meaning", "greek": "νερό", "user_answer": "x", "answer": "water",
         "score": 0, "correct": False, "mastery_dimension": "vocabulary_mastery"},
        {"type": "choose_meaning", "greek": "γεια", "user_answer": "hello", "answer": "hello",
         "score": 100, "correct": True, "mastery_dimension": "vocabulary_mastery"},
    ], source="learn", node_key="A1-U01-1")
    assert n == 2
    assert len(database.list_exercise_attempts(node_key="A1-U01-1")) == 2
    weak = {w["greek"] for w in database.weak_words_from_attempts()}
    assert "νερό" in weak       # 0% average → weak
    assert "γεια" not in weak   # 100% average → not weak


# ── grading: the backend re-grades and gates ──────────────────────────────────
def test_grading_recomputes_correctness_and_gates():
    exercises = [
        {"type": "learn", "greek": "γεια", "english": "hello"},
        {"type": "choose_meaning", "greek": "γεια", "prompt": "γεια", "answer": "hello", "choices": ["hello", "water"]},
        {"type": "choose_meaning", "greek": "νερό", "prompt": "νερό", "answer": "water", "choices": ["water", "hello"]},
    ]
    # The client claims a perfect score, but the 2nd answer is actually wrong.
    attempts = [
        {"index": 1, "type": "choose_meaning", "user_answer": "hello", "score": 100, "greek": "γεια"},
        {"index": 2, "type": "choose_meaning", "user_answer": "hello", "score": 100, "greek": "νερό"},
    ]
    g = grading.grade_node(exercises, attempts, "new_concept", "lesson")
    assert g["total"] == 2 and g["correct"] == 1   # learn slot not scored; 1 of 2 correct
    assert g["score"] == 50.0                       # NOT the client's 100
    assert g["passed"] is False                     # 1/2 < 70%
    assert "νερό" in g["weak_words"]
    assert g["dimensions"]["vocabulary_mastery"]["score"] == 50.0


def test_grading_dictation_is_accent_tolerant_and_passes():
    exercises = [{"type": "dictation", "greek": "καλημέρα", "answer": "καλημέρα"}]
    g = grading.grade_node(exercises, [{"index": 0, "type": "dictation", "user_answer": "καλημερα"}], "story", "lesson")
    assert g["correct"] == 1 and g["passed"] is True


# ── endpoint: /api/learn/node/complete is authoritative + gated ───────────────
def _seed_node(node_key="A1-U01-1"):
    exercises = [
        {"type": "learn", "greek": "γεια", "english": "hello"},
        {"type": "choose_meaning", "greek": "γεια", "prompt": "γεια", "answer": "hello", "choices": ["hello", "water"]},
        {"type": "choose_meaning", "greek": "νερό", "prompt": "νερό", "answer": "water", "choices": ["water", "hello"]},
    ]
    database.save_learn_node_exercises(node_key, "A1-U01", "lesson", "Greetings", exercises, "test")
    return exercises


def test_node_complete_ignores_client_score_and_gates(client):
    _seed_node()
    fail = client.post("/api/learn/node/complete", json={
        "node_key": "A1-U01-1", "unit_id": "A1-U01", "kind": "lesson", "caption": "Greetings",
        "score": 100,   # a lie — should be ignored
        "attempts": [
            {"index": 1, "type": "choose_meaning", "user_answer": "hello", "greek": "γεια"},
            {"index": 2, "type": "choose_meaning", "user_answer": "hello", "greek": "νερό"},
        ],
    }).json()
    assert fail["score"] == 50.0
    assert fail["passed"] is False
    assert fail["status"] == "attempted"   # mastery gate: not completed
    assert len(database.list_exercise_attempts("A1-U01-1")) == 2

    ok = client.post("/api/learn/node/complete", json={
        "node_key": "A1-U01-1", "unit_id": "A1-U01", "kind": "lesson", "caption": "Greetings",
        "attempts": [
            {"index": 1, "type": "choose_meaning", "user_answer": "hello", "greek": "γεια"},
            {"index": 2, "type": "choose_meaning", "user_answer": "water", "greek": "νερό"},
        ],
    }).json()
    assert ok["score"] == 100.0
    assert ok["passed"] is True
    assert ok["status"] == "completed"


def test_legacy_complete_without_attempts_still_works(client):
    body = client.post("/api/learn/node/complete", json={
        "node_key": "A1-U02-0", "unit_id": "A1-U02", "kind": "vocabulary", "caption": "Words", "score": 90,
    }).json()
    assert body["status"] == "completed" and body["score"] == 90


# ── endpoint: backend-owned path graph + unlock ───────────────────────────────
def test_learn_path_unlock_semantics(client):
    path = client.get("/api/learn/path").json()
    assert path["level"] == "A1"
    assert path["units"][0]["nodes"][0]["status"] == "current"
    assert path["units"][0]["nodes"][1]["status"] == "locked"
    assert path["units"][-1]["locked"] is True

    database.complete_learn_node("A1-U01-0", 95.0, unit_id="A1-U01", kind="pronunciation", status="completed")
    path2 = client.get("/api/learn/path").json()
    assert path2["units"][0]["nodes"][0]["status"] == "completed"
    assert path2["units"][0]["nodes"][1]["status"] == "current"
    assert path2["completed"] >= 1


# ── endpoint: pronunciation analysis writes CEFR evidence on the backend ──────
def test_analyze_records_pronunciation_cefr_attempt(client, monkeypatch):
    monkeypatch.setattr("pipeline.phoneme_extractor.extract_phonemes", lambda path: ["n", "e"])
    monkeypatch.setattr("pipeline.reference.get_reference_phonemes", lambda word, language="el": ["n", "e"])
    monkeypatch.setattr("pipeline.transcriber.transcribe",
                        lambda path, language="el", initial_prompt=None, fast=False: {"transcript": "ναι"})
    resp = client.post("/api/analyze",
                       files={"audio": ("rec.wav", io.BytesIO(b"RIFFx"), "audio/wav")},
                       data={"word": "ναι", "word_ipa": "n e", "category": "greetings", "language": "el"})
    assert resp.status_code == 200, resp.text
    conn = database.get_db()
    rows = conn.execute("SELECT greek, section_key FROM curriculum_attempts WHERE section_key='pronunciation'").fetchall()
    conn.close()
    assert len(rows) >= 1
    assert rows[0]["greek"] == "ναι"
