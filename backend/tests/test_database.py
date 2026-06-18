"""Unit tests for the SQLite progress store + FSRS spaced-repetition logic.

Each test runs against a throwaway database file (via the `temp_db` fixture)
so the developer's real progress DB is never touched.
"""
import importlib
from datetime import datetime, timezone

import pytest

import database
from config import settings


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    """Point the database module at a fresh, isolated SQLite file."""
    db_file = tmp_path / "test_greek_coach.db"
    monkeypatch.setattr(settings, "database_path", str(db_file))
    database.init_db()
    return str(db_file)


# ──────────────────────────────────────────────
# schema / init
# ──────────────────────────────────────────────

def test_init_db_creates_tables(temp_db):
    conn = database.get_db()
    names = {r["name"] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()}
    conn.close()
    assert {"practice_sessions", "vocabulary_progress", "daily_stats", "settings_store"} <= names


# ──────────────────────────────────────────────
# record_practice
# ──────────────────────────────────────────────

def test_get_db_sets_busy_timeout(temp_db):
    conn = database.get_db()
    timeout_ms = conn.execute("PRAGMA busy_timeout").fetchone()[0]
    conn.close()
    assert timeout_ms >= 30000


def test_record_practice_persists_session(temp_db):
    database.record_practice(
        word="ναι", word_ipa="ne",
        user_phonemes=["n", "e"], reference_phonemes=["n", "e"],
        score=92.0, errors=[], feedback="Great!", category="greetings",
    )
    conn = database.get_db()
    row = conn.execute("SELECT * FROM practice_sessions").fetchone()
    conn.close()
    assert row["word"] == "ναι"
    assert row["score"] == 92.0
    assert row["category"] == "greetings"


def test_record_practice_updates_daily_stats_average(temp_db):
    database.record_practice("a", "a", ["a"], ["a"], 80.0, [], "ok", "food")
    database.record_practice("b", "b", ["b"], ["b"], 100.0, [], "ok", "food")
    conn = database.get_db()
    row = conn.execute("SELECT words_practiced, avg_score FROM daily_stats").fetchone()
    conn.close()
    assert row["words_practiced"] == 2
    assert row["avg_score"] == pytest.approx(90.0)


# ──────────────────────────────────────────────
# update_vocab_progress (FSRS)
# ──────────────────────────────────────────────

def test_first_good_review_creates_learning_card(temp_db):
    database.update_vocab_progress("kala", "greetings", 100.0)
    conn = database.get_db()
    row = conn.execute("SELECT * FROM vocabulary_progress WHERE word='kala'").fetchone()
    conn.close()
    assert row["state"] > 0                     # moved past New
    assert row["stability"] > 0                  # stability assigned
    assert row["total_attempts"] == 1


def test_repeated_good_reviews_grow_stability(temp_db):
    database.update_vocab_progress("kala", "greetings", 100.0)
    conn = database.get_db()
    first = conn.execute("SELECT stability FROM vocabulary_progress WHERE word='kala'").fetchone()
    conn.close()
    database.update_vocab_progress("kala", "greetings", 100.0)
    conn = database.get_db()
    second = conn.execute("SELECT stability, total_attempts FROM vocabulary_progress WHERE word='kala'").fetchone()
    conn.close()
    assert second["stability"] >= first["stability"]
    assert second["total_attempts"] == 2


def test_low_score_increments_lapses(temp_db):
    database.update_vocab_progress("kala", "greetings", 100.0)
    database.update_vocab_progress("kala", "greetings", 100.0)
    database.update_vocab_progress("kala", "greetings", 20.0)  # Again
    conn = database.get_db()
    row = conn.execute("SELECT * FROM vocabulary_progress WHERE word='kala'").fetchone()
    conn.close()
    assert row["lapses"] >= 1


def test_repeated_failures_keep_difficulty_bounded(temp_db):
    for _ in range(10):
        database.update_vocab_progress("hard", "verbs", 0.0)
    conn = database.get_db()
    row = conn.execute("SELECT difficulty, lapses FROM vocabulary_progress WHERE word='hard'").fetchone()
    conn.close()
    assert row["lapses"] >= 10
    assert row["difficulty"] <= 10.0               # FSRS clamps difficulty internally


# ──────────────────────────────────────────────
# queries
# ──────────────────────────────────────────────

def test_due_words_includes_recently_lapsed(temp_db):
    database.update_vocab_progress("kala", "greetings", 100.0)   # Good → future due
    database.update_vocab_progress("poli", "adverbs", 20.0)      # Again → due very soon
    due = database.get_due_words()
    assert isinstance(due, list)
    # The lapsed word should appear as due; the good word likely won't
    due_words = {r["word"] for r in due}
    assert "poli" in due_words


def test_good_review_pushes_due_into_future(temp_db):
    database.update_vocab_progress("kala", "greetings", 100.0)
    conn = database.get_db()
    row = conn.execute("SELECT next_review FROM vocabulary_progress WHERE word='kala'").fetchone()
    conn.close()
    due = datetime.fromisoformat(row["next_review"])
    now = datetime.now(timezone.utc)
    assert due > now  # scheduled in the future


def test_concept_mastery_upsert_and_average_stability(temp_db):
    first = database.update_concept_mastery(
        "a1.vocabulary.greetings", "vocabulary_mastery", 90.0, is_production=True
    )
    database.update_concept_mastery("a1.vocabulary.greetings", "vocabulary", 80.0)

    mastery = database.get_concept_mastery("a1.vocabulary.greetings")
    row = mastery["vocabulary"]

    assert first["dimension"] == "vocabulary"
    assert first["state_before"] == {}
    assert first["state_after"]["stability"] > 0
    assert row["attempts"] == 2
    assert row["production_attempts"] == 1
    assert row["last_score"] == 80.0
    assert database.avg_stability("vocabulary_mastery") > 0


def test_progress_stats_shape(temp_db):
    database.record_practice("a", "a", ["a"], ["x"],
                             50.0, [{"type": "substitution", "produced": "a", "expected": "x"}],
                             "fb", "food")
    stats = database.get_progress_stats()
    assert stats["total_sessions"] == 1
    assert stats["avg_score"] == 50.0
    assert isinstance(stats["daily_history"], list)
    assert isinstance(stats["by_category"], list)
    assert isinstance(stats["top_phoneme_errors"], list)
    # The single substitution error should be aggregated.
    assert any(e["pattern"] == "a→x" for e in stats["top_phoneme_errors"])
