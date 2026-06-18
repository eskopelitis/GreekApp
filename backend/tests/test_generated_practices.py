import database
from config import settings


def test_generated_practice_lifecycle(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "generated.db"))
    database.init_db()

    lesson = {
        "title": "Food Speaking Practice",
        "estimated_minutes": 20,
        "source": "fallback",
        "drills": [{"type": "recall", "title": "Recall", "instructions": "Say it.", "items": []}],
    }

    saved = database.save_generated_practice(
        lesson=lesson,
        request="practice food",
        category="food",
        skill="speaking",
        difficulty="beginner",
    )

    assert saved["id"] > 0
    assert saved["title"] == "Food Speaking Practice"
    assert saved["lesson"]["drills"][0]["type"] == "recall"
    assert saved["completed"] is False

    listed = database.list_generated_practices()
    assert len(listed) == 1
    assert listed[0]["id"] == saved["id"]

    fetched = database.get_generated_practice(saved["id"])
    assert fetched["lesson"]["title"] == "Food Speaking Practice"

    completed = database.complete_generated_practice(saved["id"])
    assert completed["completed"] is True
    assert completed["completed_at"]


def test_missing_generated_practice_returns_none(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "generated_missing.db"))
    database.init_db()

    assert database.get_generated_practice(9999) is None
    assert database.complete_generated_practice(9999) is None
