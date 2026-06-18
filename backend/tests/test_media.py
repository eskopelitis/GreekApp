"""Tests for the media studio (songs + video transcripts)."""
import json

import pytest

from pipeline.media import (
    clean_transcript,
    analyze_media,
    build_lesson_plan,
    build_exercises,
    build_node_exercises,
    media_exercises_fresh,
    onboarding_pass_condition,
    MEDIA_EXERCISE_VERSION,
    LESSON_CONCEPT,
)


EASY_GREEK = (
    "είναι οι έλληνες και οι ελληνίδες περήφανοι και περήφανες για την0:088 "
    "secondsελλάδα θέλω να μου πείτε άμα είσαστε περήφανοι που είστε ελληνίδα ε "
    "είμαι περήφανη που είμαι0:1515 secondsελληνίδα εγώ αλλά δεν είμαι περήφανη "
    "για πολλά άλλα πράγματα που συμβαίνουν [μουσική]1:011 minute, 1 secondτέλος"
)

SONG = "Φεγγάρι μου λαμπρό\nφέγγε μου να περπατώ\nνα πάω στην αγαπώ"


def test_clean_transcript_strips_timecodes_and_brackets():
    cleaned = clean_transcript(EASY_GREEK)
    assert "seconds" not in cleaned
    assert "minute" not in cleaned
    assert "[μουσική]" not in cleaned
    assert ":" not in cleaned  # no mm:ss markers left
    # The Greek words on either side of a timecode are preserved.
    assert "ελλάδα" in cleaned
    assert "ελληνίδα" in cleaned


def test_clean_transcript_keeps_song_newlines():
    cleaned = clean_transcript(SONG)
    assert cleaned.count("\n") == 2


def test_analyze_video_fallback_structure():
    # No LLM in tests -> deterministic fallback.
    analysis = analyze_media("video", "Are you proud?", EASY_GREEK, {"vocabulary": {}})
    assert analysis["kind"] == "video"
    assert analysis["source"] == "fallback"
    assert analysis["overall_level"] in {"A1", "A2", "B1", "B2"}
    assert len(analysis["vocab"]) > 0
    # Every vocab item carries a CEFR level flag.
    assert all(v["level"] for v in analysis["vocab"])
    assert all(v["english"] for v in analysis["vocab"])
    assert "questions" in analysis and len(analysis["questions"]) >= 1
    assert "response_prompts" in analysis and len(analysis["response_prompts"]) >= 1
    # Stopwords like "και" should not be drilled as new vocab.
    greeks = {v["greek"].lower() for v in analysis["vocab"]}
    assert "και" not in greeks


def test_analyze_song_fallback_no_questions():
    analysis = analyze_media("song", "Φεγγάρι", SONG, {"vocabulary": {}})
    assert analysis["kind"] == "song"
    assert "questions" not in analysis
    assert analysis["sections"][0]["lines"]


def test_analyze_rejects_non_greek():
    with pytest.raises(ValueError):
        analyze_media("song", "English", "this is only english text", {"vocabulary": {}})


def test_build_lesson_plan_order_and_gating():
    analysis = analyze_media("video", "Proud", EASY_GREEK, {"vocabulary": {}})
    plan = build_lesson_plan(analysis)
    kinds = [l["kind"] for l in plan]
    # Vocab must come before speaking/response (learn words first).
    assert "vocab" in kinds
    if "speaking" in kinds:
        assert kinds.index("vocab") < kinds.index("speaking")
    if "response" in kinds:
        assert kinds.index("vocab") < kinds.index("response")
    # Every lesson carries items.
    assert all(l["payload"]["items"] is not None for l in plan)


def test_build_exercises_structure_and_distractors():
    items = [
        {"greek": "περήφανος", "english": "proud", "level": "A2"},
        {"greek": "ιστορία", "english": "history", "level": "A2"},
        {"greek": "λαός", "english": "people", "level": "A1"},
    ]
    curriculum = {"vocabulary": {"basics": [
        {"greek": "σπίτι", "english": "house"}, {"greek": "νερό", "english": "water"},
    ]}}
    exercises = build_exercises(items, curriculum)
    kinds = {e["type"] for e in exercises}
    # There is a learn card for every word, plus mixed checks.
    learns = [e for e in exercises if e["type"] == "learn"]
    assert len(learns) == 3
    assert {"choose_meaning", "choose_word", "fill_blank", "dictation",
            "picture_choice", "listening_comprehension", "match_pairs"} <= kinds
    assert all(l["english"] for l in learns)

    for e in exercises:
        if e["type"] in {"choose_meaning", "choose_word", "fill_blank"}:
            # The correct answer must be among the choices, with real distractors.
            assert e["answer"] in e["choices"]
            assert len(e["choices"]) >= 2
            assert len(set(e["choices"])) == len(e["choices"])  # no dupes
        if e["type"] != "learn":
            assert e.get("mastery_dimension")


def test_build_exercises_handles_missing_english():
    # Missing analysis definitions are backfilled before cards reach the UI.
    items = [{"greek": "άμα", "english": "", "level": "B1"}]
    exercises = build_exercises(items, {"vocabulary": {}})
    learns = [e for e in exercises if e["type"] == "learn"]
    assert learns
    assert learns[0]["greek"] == "άμα"
    assert learns[0]["english"] == "if; when"
    assert all(e.get("_media_generation_version") == MEDIA_EXERCISE_VERSION for e in exercises)


def test_media_exercise_cache_versioning():
    stale = {"exercises": [{"type": "learn", "greek": "άμα", "english": ""}]}
    fresh = {"exercise_version": MEDIA_EXERCISE_VERSION, "exercises": [{"type": "learn"}]}
    assert media_exercises_fresh(stale) is False
    assert media_exercises_fresh(fresh) is True


def test_build_node_exercises_speaking_kind_adds_speak_steps():
    curriculum = {"vocabulary": {"greetings": [
        {"greek": "γεια", "english": "hi"}, {"greek": "καλημέρα", "english": "good morning"},
        {"greek": "ευχαριστώ", "english": "thank you"},
    ]}}
    ex = build_node_exercises("pronunciation", "Greetings & Intros", curriculum)
    assert any(e["type"] == "speak" for e in ex)
    assert any(e["type"] == "learn" for e in ex)


def test_build_node_exercises_non_speaking_kind_no_speak():
    curriculum = {"vocabulary": {"greetings": [
        {"greek": "γεια", "english": "hi"}, {"greek": "καλημέρα", "english": "good morning"},
    ]}}
    ex = build_node_exercises("checkpoint", "Unit Checkpoint", curriculum)
    assert all(e["type"] != "speak" for e in ex)
    assert len(ex) > 0


def test_unit1_onboarding_starts_with_non_mic_success_and_coaches_speech():
    ex = build_node_exercises("pronunciation", "Alphabet & First Sounds", {"vocabulary": {}}, unit_id="A1-U01")

    assert ex[0]["type"] == "warmup_recognition"
    assert ex[0]["counts_for_mastery"] is False
    assert ex[1]["type"] == "warmup_recognition"
    assert all(e["type"] != "speak" for e in ex[:2])

    spoken = [e for e in ex if e["type"] == "speak"]
    assert spoken
    assert all(e["coached"] is True for e in spoken)
    assert all(e["counts_for_mastery"] is False for e in spoken)


def test_unit1_pass_condition_removes_gop_gate():
    condition = onboarding_pass_condition("A1-U01", "pronunciation")

    assert condition["gop_target"] is None
    assert condition["includes_spoken"] is False
    assert condition["coached_spoken"] is True


def test_learn_node_db_roundtrip(tmp_path, monkeypatch):
    import config
    import database
    db_file = tmp_path / "learn_test.db"
    monkeypatch.setattr(config.settings, "database_path", str(db_file))
    database.init_db()

    assert database.list_learn_nodes() == {}
    database.save_learn_node_exercises("A1-U01-0", "A1-U01", "lesson", "Greetings",
                                       [{"type": "learn", "greek": "γεια"}], "deepseek")
    node = database.get_learn_node("A1-U01-0")
    assert node["exercises"][0]["greek"] == "γεια"
    assert node["status"] == "available"

    database.complete_learn_node("A1-U01-0", 90.0, unit_id="A1-U01", kind="lesson", caption="Greetings")
    prog = database.list_learn_nodes()
    assert prog["A1-U01-0"]["status"] == "completed"
    assert prog["A1-U01-0"]["score"] == 90.0
    # Completing keeps the cached exercises intact.
    assert database.get_learn_node("A1-U01-0")["exercises"] is not None


def test_lesson_concept_mapping_covers_kinds():
    for kind in ("vocab", "phrases", "comprehension", "speaking", "response"):
        section, skill = LESSON_CONCEPT[kind]
        assert section and skill


def test_db_roundtrip_and_completion(tmp_path, monkeypatch):
    # Use an isolated DB file.
    import config
    import database
    db_file = tmp_path / "media_test.db"
    monkeypatch.setattr(config.settings, "database_path", str(db_file))
    database.init_db()

    analysis = analyze_media("video", "Proud", EASY_GREEK, {"vocabulary": {}})
    plan = build_lesson_plan(analysis)
    item = database.save_media_item(
        "video", analysis["title"], analysis, raw_text=EASY_GREEK,
        level=analysis["overall_level"], source="fallback", lessons=plan,
    )
    assert item["lesson_total"] == len(plan)
    assert item["lessons"][0]["status"] == "available"
    assert item["lessons"][1]["status"] == "locked"

    # Completing the first lesson unlocks the second.
    result = database.complete_media_lesson(item["lessons"][0]["id"], 88.0)
    assert result["lesson_done"] == 1
    assert result["next_unlocked"] == item["lessons"][1]["id"]

    refreshed = database.get_media_item(item["id"])
    assert refreshed["lessons"][0]["status"] == "done"
    assert refreshed["lessons"][1]["status"] == "available"

    # Listing returns a compact progress summary.
    listed = database.list_media_items(kind="video")
    assert listed[0]["lesson_done"] == 1

    assert database.delete_media_item(item["id"]) is True
    assert database.get_media_item(item["id"]) is None
