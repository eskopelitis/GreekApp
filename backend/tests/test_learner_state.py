"""Phase 1 acceptance tests for the deterministic, cached Home snapshot.

Covers the three invariants:
  1. GET /api/home issues no LLM call.
  2. Recording an attempt updates the snapshot (compute-on-write).
  3. Startup hydrates from the persisted snapshot without recomputing.
"""
import pytest
from fastapi.testclient import TestClient

import database
import main
from config import settings
from pipeline import learner_state
from pipeline import llm_client


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "learner_state_test.db"))
    main._curriculum = None
    # The snapshot is a per-process singleton — reset it so a snapshot built from
    # a previous test's temp DB never leaks into this one.
    learner_state._SNAPSHOT = None
    database.init_db()
    return TestClient(main.app)


def test_home_endpoint_makes_no_llm_call(client, monkeypatch):
    """Any real provider call goes through requests.post in llm_client. If GET
    /api/home triggers one, this blows up. Status probes (requests.get) are fine."""
    def _boom(*args, **kwargs):
        raise AssertionError("Home read path must never call the LLM (requests.post)")

    monkeypatch.setattr(llm_client.requests, "post", _boom)

    resp = client.get("/api/home")
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["source"] == "snapshot"
    assert body["greeting"]["source"] == "fallback"  # deterministic bank, not AI
    assert "due_count" in body
    assert body["recommended_practice"]["source"] == "progress_engine"
    assert "raw_markdown" not in body


def test_home_greeting_is_deterministic(client, monkeypatch):
    """The greeting endpoint must also be LLM-free (no tokens on reload)."""
    monkeypatch.setattr(
        llm_client.requests, "post",
        lambda *a, **k: (_ for _ in ()).throw(AssertionError("greeting called LLM")),
    )
    resp = client.get("/api/home/greeting")
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["source"] == "fallback"
    assert body["question"]
    assert "id" in body  # stable id so the answer flow still works


def test_recording_attempt_updates_snapshot(client):
    """Compute-on-write: a recorded attempt refreshes the derived Home snapshot."""
    before = client.get("/api/home").json()
    target_tag = before["recommended_practice"]["concept_tag"]
    before_gen = before["generated_at"]

    # Record a weak attempt on a real catalog concept.
    resp = client.post("/api/curriculum/attempts", json={
        "concept_tag": target_tag,
        "concept_title": "snapshot test",
        "section_key": before["recommended_practice"]["section_key"],
        "skill_type": "vocabulary",
        "score": 20,
        "mastered": False,
    })
    assert resp.status_code == 200, resp.text

    after = client.get("/api/home").json()
    # The snapshot was rebuilt (timestamp advanced) ...
    assert after["generated_at"] != before_gen
    # ... and the weak attempt surfaces deterministically in weak concepts.
    weak_tags = {c.get("concept_tag") for c in after["weak_concepts"]}
    review_tags = {c.get("concept_tag") for c in after["review_due"]}
    assert target_tag in weak_tags or target_tag in review_tags


def test_startup_hydrates_from_snapshot_without_recompute(client, monkeypatch):
    """If a fresh snapshot is already persisted, startup hydration must load it
    straight from the table and NOT rebuild from the curriculum/attempt tables."""
    from datetime import date

    sentinel = {
        "level": "A1",
        "source": "snapshot",
        "generated_at": "sentinel",
        "daily_plan": {"date": date.today().isoformat()},  # today → not stale
        "recommended_practice": {
            "source": "progress_engine",
            "lesson_shape": "new_concept",
            "shape_reason": "Fresh focus due.",
        },
        "quick_pick": {"title": "2-minute review"},
        "retention": {"streak": {"current": 1}},
        "greeting": {"id": 1, "question": "test", "question_en": "", "category": "x", "source": "fallback"},
        "marker": "persisted-not-rebuilt",
    }
    database.write_learner_state(sentinel)
    learner_state._SNAPSHOT = None

    # If hydrate rebuilds, it calls build_snapshot — make that fail loudly.
    def _boom(*args, **kwargs):
        raise AssertionError("hydrate must not recompute when a fresh snapshot exists")

    monkeypatch.setattr(learner_state, "build_snapshot", _boom)

    hydrated = learner_state.hydrate()
    assert hydrated["marker"] == "persisted-not-rebuilt"
    assert hydrated["generated_at"] == "sentinel"


def test_stale_snapshot_is_rebuilt_on_hydrate(client):
    """A snapshot from an earlier day is stale and must be rebuilt from tables."""
    stale = {
        "level": "A1",
        "source": "snapshot",
        "generated_at": "old",
        "daily_plan": {"date": "2000-01-01"},  # yesterday-ish → stale
        "greeting": {"id": 1, "question": "old", "question_en": "", "category": "x", "source": "fallback"},
    }
    database.write_learner_state(stale)
    learner_state._SNAPSHOT = None

    hydrated = learner_state.hydrate()
    assert hydrated["generated_at"] != "old"
    assert hydrated["daily_plan"]["date"] != "2000-01-01"


def test_old_schema_snapshot_is_rebuilt_on_hydrate(client):
    """A persisted snapshot from before retention/lesson-shapes should be
    upgraded instead of served forever just because its daily plan is current."""
    from datetime import date

    old_schema = {
        "level": "A1",
        "source": "snapshot",
        "generated_at": "old-schema",
        "daily_plan": {"date": date.today().isoformat()},
        "recommended_practice": {"source": "progress_engine"},
        "greeting": {"id": 1, "question": "old", "question_en": "", "category": "x", "source": "fallback"},
    }
    database.write_learner_state(old_schema)
    learner_state._SNAPSHOT = None

    hydrated = learner_state.hydrate()
    assert hydrated["generated_at"] != "old-schema"
    assert hydrated["quick_pick"]
    assert hydrated["retention"]
    assert hydrated["recommended_practice"]["lesson_shape"]
    assert hydrated["recommended_practice"]["shape_reason"]
