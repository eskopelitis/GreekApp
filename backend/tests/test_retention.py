"""Tests for the humane retention layer (Phase 2).

Cover the streak/earned-freeze state machine, the low-floor session counting
toward streak + mastery pool, the deterministic Home retention block, and the
NON-GOAL guarantee (no XP / hearts / leagues anywhere in the snapshot).
"""
import json
from datetime import date, timedelta

import pytest

import database
from config import settings


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    db_file = tmp_path / "test_retention.db"
    monkeypatch.setattr(settings, "database_path", str(db_file))
    database.init_db()
    return str(db_file)


@pytest.fixture
def curriculum():
    with open(settings.data_path, "r", encoding="utf-8") as f:
        return json.load(f)


def _d(s: str) -> date:
    return date.fromisoformat(s)


# ── Streak state machine ─────────────────────────────────────

def test_consecutive_days_grow_streak(temp_db):
    from pipeline import retention
    assert retention.register_activity(_d("2026-06-01"))["streak"] == 1
    assert retention.register_activity(_d("2026-06-02"))["streak"] == 2
    assert retention.register_activity(_d("2026-06-03"))["streak"] == 3


def test_same_day_is_idempotent(temp_db):
    from pipeline import retention
    retention.register_activity(_d("2026-06-01"))
    second = retention.register_activity(_d("2026-06-01"))
    assert second["changed"] is False
    assert second["streak"] == 1
    state = database.read_retention_state()
    assert state["streak_count"] == 1


def test_missed_day_without_freeze_resets(temp_db):
    from pipeline import retention
    for day in ("2026-06-01", "2026-06-02", "2026-06-03"):
        retention.register_activity(_d(day))
    # Skip 06-04 entirely; return on 06-05 with no freeze banked yet.
    event = retention.register_activity(_d("2026-06-05"))
    assert event["streak"] == 1
    assert event["freeze_used"] == 0


def test_missed_day_with_freeze_preserves_streak(temp_db):
    from pipeline import retention
    # Build a 5-day streak so a freeze is earned at the day-5 landmark.
    days = ["2026-06-01", "2026-06-02", "2026-06-03", "2026-06-04", "2026-06-05"]
    for day in days:
        ev = retention.register_activity(_d(day))
    assert ev["streak"] == 5
    state = database.read_retention_state()
    assert state["freezes_available"] == 1  # earned, not bought

    # Miss 06-06, return 06-07: the earned freeze covers the gap, streak continues.
    event = retention.register_activity(_d("2026-06-07"))
    assert event["freeze_used"] == 1
    assert event["streak"] == 6
    assert database.read_retention_state()["freezes_available"] == 0


def test_freeze_is_earned_at_landmark_and_capped(temp_db):
    from pipeline import retention
    day = _d("2026-06-01")
    earned = 0
    for _ in range(retention.FREEZE_EARN_EVERY * (retention.MAX_FREEZES + 2)):
        ev = retention.register_activity(day)
        earned += ev["freeze_earned"]
        day = day + timedelta(days=1)
    state = database.read_retention_state()
    assert state["freezes_available"] == retention.MAX_FREEZES  # capped
    assert earned == retention.MAX_FREEZES


def test_milestone_recognized_once(temp_db):
    from pipeline import retention
    day = _d("2026-06-01")
    crossings = []
    for _ in range(8):  # crosses the 3 and 7 landmarks
        ev = retention.register_activity(day)
        if ev["new_milestone"]:
            crossings.append(ev["new_milestone"])
        day = day + timedelta(days=1)
    assert crossings == [3, 7]


# ── Daily goal ───────────────────────────────────────────────

def test_set_daily_goal_persists_and_validates(temp_db):
    from pipeline import retention
    assert retention.set_daily_goal("quick")["daily_goal"] == "quick"
    assert database.read_retention_state()["daily_goal"] == "quick"
    # Unknown goal falls back to the default.
    assert retention.set_daily_goal("bogus")["daily_goal"] == retention.DEFAULT_GOAL


# ── Home retention block ─────────────────────────────────────

def test_build_block_is_deterministic_and_complete(temp_db):
    from pipeline import retention
    retention.register_activity(date.today())
    block = retention.build_block(due_count=3, weak_concepts=[{"title": "Articles"}])
    assert block["streak"] == 1
    assert block["active_today"] is True
    assert block["nudge"]  # always a specific, non-empty nudge
    assert "required_examples" in block["pool"]
    assert block["daily_goal_label"]


def test_quick_pick_prefers_due_then_weak(temp_db):
    from pipeline import retention
    due = retention.build_quick_pick({"review_due": [{"concept_tag": "a1.vocabulary.x", "section_key": "vocabulary"}]})
    assert due["mode"] == "quick" and due["kind"] == "review"
    weak = retention.build_quick_pick({"weak_concepts": [{"title": "Cases", "concept_tag": "a1.grammar.cases"}]})
    assert weak["kind"] == "warmup" and "Cases" in weak["title"]


# ── Low-floor session counts toward streak + mastery pool ────

def test_quick_session_adds_to_pool_and_marks_streak(temp_db, curriculum):
    from pipeline import curriculum_engine

    before = database.mastery_pool_stats("A1")["raw_accumulated"]

    # A passing attempt on a fresh concept (what the quick-complete endpoint does).
    curriculum_engine.record_attempt({
        "concept_tag": "a1.vocabulary.quick-greetings",
        "concept_title": "Quick 2-minute session",
        "level": "A1",
        "section_key": "vocabulary",
        "skill_type": "vocabulary",
        "score": 90,
    })
    # Second attempt so mastery (averaged) crosses the pool threshold.
    curriculum_engine.record_attempt({
        "concept_tag": "a1.vocabulary.quick-greetings",
        "level": "A1",
        "section_key": "vocabulary",
        "skill_type": "vocabulary",
        "score": 90,
    })

    after = database.mastery_pool_stats("A1")["raw_accumulated"]
    assert after > before  # added to the pool
    assert database.read_retention_state()["last_active_date"] == date.today().isoformat()


def test_quick_exercises_are_well_formed(temp_db, curriculum):
    from pipeline import retention
    ex = retention.build_quick_exercises(curriculum, due_words=[], limit=4)
    assert 1 <= len(ex) <= 5
    # The low-floor session leads with a match_pairs warm-up (Phase 4), then
    # recognition items; every item routes to a mastery dimension.
    assert any(e["type"] == "match_pairs" for e in ex)
    for e in ex:
        assert e.get("mastery_dimension")
        if e["type"] == "choose_meaning":
            assert e["answer"] in e["choices"]
            assert e["greek"] and e["english"]
        elif e["type"] == "match_pairs":
            assert len(e["pairs"]) >= 3


# ── NON-GOAL guarantee ───────────────────────────────────────

def _all_keys(obj):
    keys = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.add(str(k).lower())
            keys |= _all_keys(v)
    elif isinstance(obj, list):
        for item in obj:
            keys |= _all_keys(item)
    return keys


def test_snapshot_has_no_xp_hearts_or_leagues(temp_db, curriculum, monkeypatch):
    from pipeline import learner_state
    monkeypatch.setattr(learner_state, "_load_curriculum", lambda: curriculum)
    snapshot = learner_state.build_snapshot(curriculum)
    keys = _all_keys(snapshot)
    assert keys.isdisjoint({"xp", "hearts", "league", "leagues", "lives", "energy", "gems"})
    # Study Next returns both a full pick and a quick pick.
    assert snapshot.get("recommended_practice")
    assert snapshot.get("quick_pick", {}).get("mode") == "quick"
    assert snapshot.get("retention", {}).get("nudge")
