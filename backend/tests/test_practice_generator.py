import pytest

from pipeline import practice_generator as pg


@pytest.fixture
def curriculum():
    return {
        "vocabulary": {
            "greetings": [
                {"greek": "γεια", "english": "hi", "ipa": "ja", "transliteration": "ya", "difficulty": 1},
                {"greek": "ναι", "english": "yes", "ipa": "ne", "transliteration": "ne", "difficulty": 1},
            ],
            "food": [
                {"greek": "νερό", "english": "water", "ipa": "ne'ro", "transliteration": "ne-RO", "difficulty": 1},
                {"greek": "καφές", "english": "coffee", "ipa": "ka'fes", "transliteration": "ka-FES", "difficulty": 1},
            ],
        }
    }


def test_fallback_practice_lesson_is_runnable(curriculum):
    lesson = pg.fallback_practice_lesson(
        user_request="practice cafe words",
        category="food",
        skill="speaking",
        difficulty="beginner",
        minutes=15,
        curriculum=curriculum,
        progress={"total_sessions": 0, "top_phoneme_errors": []},
        due_words=[],
    )

    assert lesson["title"] == "Speaking - Food Practice"
    assert lesson["estimated_minutes"] == 15
    assert lesson["target_categories"] == ["food"]
    assert lesson["drills"]
    assert any(item["greek"] == "νερό" for item in lesson["new_words"])


def test_generate_practice_falls_back_when_lm_fails(curriculum, monkeypatch):
    monkeypatch.setattr(pg, "_call_lm_json", lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("offline")))

    lesson = pg.generate_practice_lesson(
        user_request="ordering coffee",
        category="food",
        skill="speaking",
        difficulty="beginner",
        minutes=20,
        curriculum=curriculum,
        progress={"total_sessions": 3, "top_phoneme_errors": []},
        due_words=[],
    )

    assert lesson["source"] == "fallback"
    assert lesson["estimated_minutes"] == 20
    assert len(lesson["drills"]) >= 3


def test_generate_practice_accepts_valid_lm_json(curriculum, monkeypatch):
    monkeypatch.setattr(pg, "_call_lm_json", lambda *args, **kwargs: {
        "title": "Cafe Sprint",
        "level": "A1",
        "focus": "order coffee",
        "estimated_minutes": 10,
        "target_categories": ["food"],
        "skills": ["speaking"],
        "rationale": "Food needs practice.",
        "new_words": [{"greek": "καφές", "english": "coffee", "ipa": "ka'fes"}],
        "review_words": [],
        "drills": [{"type": "recall", "title": "Recall", "instructions": "Say it.", "items": [{"greek": "καφές"}]}],
        "success_criteria": ["Say coffee."],
        "tutor_notes": "Short session.",
    })

    lesson = pg.generate_practice_lesson(
        "coffee",
        "food",
        "speaking",
        "beginner",
        10,
        curriculum,
        {},
        [],
    )

    assert lesson["source"] == "local_lm"
    assert lesson["title"] == "Cafe Sprint"
    assert lesson["drills"][0]["items"][0]["greek"] == "καφές"


def test_fallback_recommendations_uses_due_and_weak_category(curriculum):
    result = pg.fallback_recommendations(
        curriculum=curriculum,
        progress={
            "by_category": [
                {"category": "food", "count": 4, "avg_score": 42},
                {"category": "greetings", "count": 8, "avg_score": 88},
            ],
            "weakest_words": [{"word": "καφές", "avg_score": 30, "attempts": 2}],
            "top_phoneme_errors": [{"pattern": "k->x", "count": 3}],
        },
        due_words=[{"word": "νερό", "category": "food"}],
    )

    assert result["source"] == "fallback"
    assert result["recommended_focus"] == "food"
    assert result["evidence"]["due_count"] == 1
    assert result["recommendations"][0]["priority"] == "high"


def test_extract_json_from_markdown_block():
    data = pg._extract_json('```json\n{"title":"ok"}\n```')
    assert data == {"title": "ok"}
