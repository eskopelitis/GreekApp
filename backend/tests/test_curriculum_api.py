import sqlite3

import pytest
from fastapi.testclient import TestClient

import database
import main
from config import settings


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "curriculum_test.db"))
    main._curriculum = None
    database.init_db()
    return TestClient(main.app)


def test_curriculum_progress_response_shape(client):
    resp = client.get("/api/curriculum/current/progress")

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["level"] == "A1"
    assert body["next_level"] == "A2"
    assert isinstance(body["overall_progress"], (int, float))
    assert len(body["section_cards"]) == 10
    assert "graduation" in body
    assert "raw_markdown" not in body


def test_curriculum_recommendations_response_shape(client):
    resp = client.get("/api/curriculum/current/recommendations")

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["recommended_practice"]["concept_tag"].startswith("a1.")
    assert body["recommended_practice"]["source"] == "progress_engine"
    assert "daily_plan" in body
    assert "provider" in body["recommended_practice"]


@pytest.mark.parametrize(
    "section_key",
    [
        "overview",
        "milestones",
        "lessons",
        "grammar",
        "vocabulary",
        "pronunciation",
        "speaking",
        "listening",
        "reading",
        "writing",
        "exam",
    ],
)
def test_curriculum_section_endpoint_per_tab(client, section_key):
    resp = client.get(f"/api/curriculum/current/section/{section_key}")

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["key"] == section_key
    assert isinstance(body["items"], list)


def test_rich_attempt_persistence_and_progress(client):
    resp = client.post("/api/curriculum/attempts", json={
        "greek": "γειά",
        "english": "hello",
        "concept_tag": "a1.vocabulary.greetings",
        "level": "A1",
        "section_key": "vocabulary",
        "skill_type": "vocabulary",
        "dimension": "vocabulary_mastery",
        "source": "learn",
        "source_id": "node-123",
        "time_spent_ms": 1200,
        "user_answer": "γειά",
        "correct_answer": "γειά",
        "score": 58,
        "phoneme_errors": [{"expected": "x", "produced": "g"}],
        "phoneme_scores": {"x": 0.4},
        "mistakes": [{"type": "missed_word"}],
        "correction": "Review the greeting again.",
        "provider": "fallback",
        "model": "",
    })

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["review_due"] is True
    assert body["status"] == "weak"

    conn = sqlite3.connect(settings.database_path)
    row = conn.execute(
        "SELECT concept_tag, score, dimension, source, source_id, time_spent_ms, fsrs_state_after "
        "FROM curriculum_attempts"
    ).fetchone()
    mastery = conn.execute("SELECT concept_tag, dimension, attempts FROM concept_mastery").fetchone()
    progress = conn.execute("SELECT concept_tag, review_due, mastery_score FROM concept_progress").fetchone()
    conn.close()
    assert row[:6] == ("a1.vocabulary.greetings", 58.0, "vocabulary", "learn", "node-123", 1200)
    assert "stability" in row[6]
    assert mastery == ("a1.vocabulary.greetings", "vocabulary", 1)
    assert progress == ("a1.vocabulary.greetings", 1, 58.0)


def test_remediation_queue_generation_and_fallback(client):
    resp = client.post("/api/curriculum/remediation", json={
        "concept_tag": "a1.vocabulary.greetings",
        "section_key": "vocabulary",
        "recent_mistake": "Missed the greeting.",
    })

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["source"] == "fallback"
    assert len(body["items"]) == 5
    assert all(item["answer"] for item in body["items"])


def test_remediation_adds_minimal_pair_drills_for_recent_pronunciation_errors(client):
    concept_tag = "a1.pronunciation.sound-rules"
    attempt = client.post("/api/curriculum/attempts", json={
        "greek": "γεια",
        "english": "hi",
        "concept_tag": concept_tag,
        "level": "A1",
        "section_key": "pronunciation",
        "skill_type": "pronunciation",
        "dimension": "pronunciation",
        "source": "pronunciation_lab",
        "source_id": "γεια",
        "score": 42,
        "phoneme_errors": [{"type": "substitution", "produced": "g", "expected": "j"}],
    })
    assert attempt.status_code == 200, attempt.text

    resp = client.post("/api/curriculum/remediation", json={
        "concept_tag": concept_tag,
        "section_key": "pronunciation",
    })

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["source"] == "minimal_pair"
    assert body["minimal_pairs_used"] > 0
    assert any(item["type"] == "minimal_pair_listen" for item in body["items"])
    assert any(item["type"] == "shadow" for item in body["items"])


def test_daily_plan_cache_and_refresh_behavior(client):
    first = client.get("/api/curriculum/current/daily-plan").json()
    second = client.get("/api/curriculum/current/daily-plan").json()
    refreshed = client.post("/api/curriculum/current/daily-plan/refresh").json()

    assert first["cached"] is False
    assert second["cached"] is True
    assert refreshed["cached"] is False
    assert first["date"] == second["date"] == refreshed["date"]


def test_level_check_start_submit_and_graduation_eligibility(client):
    started = client.post("/api/curriculum/current/level-check/start")
    assert started.status_code == 200, started.text
    start_body = started.json()
    # 7 real tasks + 2 warm-up items (Phase 7)
    assert len(start_body["tasks"]) == 9
    assert start_body.get("warmup_count") == 2

    responses = [
        {"task_id": task["id"], "concept_tag": task["concept_tag"],
         "skill_type": task["skill_type"], "score": 90, "warmup": task.get("warmup", False)}
        for task in start_body["tasks"]
    ]
    submitted = client.post("/api/curriculum/current/level-check/submit", json={
        "check_id": start_body["id"],
        "responses": responses,
    })

    assert submitted.status_code == 200, submitted.text
    body = submitted.json()
    assert body["score"] == 90
    assert body["eligible_to_graduate"] is False   # 85% + spoken needed
    assert body["missing_requirements"]


def test_lesson_start_uses_compact_prompt_payload(client, monkeypatch):
    captured = {}

    def fake_generate_practice_lesson(**kwargs):
        captured.update(kwargs)
        return {
            "title": "Greeting repair",
            "level": "A1",
            "estimated_minutes": 10,
            "skills": ["vocabulary"],
            "rationale": "Compact current-level packet.",
            "new_words": [],
            "review_words": [],
            "drills": [],
            "success_criteria": ["Recall one greeting."],
            "source": "fallback",
        }

    monkeypatch.setattr("pipeline.curriculum_engine.generate_practice_lesson", fake_generate_practice_lesson)

    resp = client.post("/api/curriculum/current/lesson/start", json={
        "concept_tag": "a1.vocabulary.greetings",
        "section_key": "vocabulary",
    })

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["lesson"]["target_concept_tag"] == "a1.vocabulary.greetings"
    assert body["source"] == "fallback"
    assert set(captured["curriculum"].keys()) == {"vocabulary"}
    assert len(captured["curriculum"]["vocabulary"]["vocabulary"]) <= 10
