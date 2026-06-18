"""Tests for the Phase 4 exercise types: scoring targets, mastery routing, the
dictation scorer, the score endpoint, and that the new types are woven into
lessons / reviews / the low-floor session with correct metadata."""
import pytest
from fastapi.testclient import TestClient

import database
import main
from config import settings
from pipeline import exercise_types, lesson_shapes
from pipeline.media import build_node_exercises


CURRICULUM = {
    "vocabulary": {
        "greetings": [
            {"greek": "γεια", "english": "hi", "level": "A1"},
            {"greek": "καλημέρα", "english": "good morning", "level": "A1"},
            {"greek": "ευχαριστώ", "english": "thank you", "level": "A1"},
            {"greek": "παρακαλώ", "english": "please", "level": "A1"},
            {"greek": "νερό", "english": "water", "level": "A1"},
        ],
    },
    "sentences": [{"greek": "Γεια σου, τι κάνεις;", "english": "Hi, how are you?"}],
}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "ex_test.db"))
    database.init_db()
    return TestClient(main.app)


# ── Routing ──────────────────────────────────────────────────

def test_mastery_dimension_routing():
    assert exercise_types.mastery_dimension("dictation") == "listening_mastery"
    assert exercise_types.mastery_dimension("match_pairs") == "vocabulary_mastery"
    assert exercise_types.mastery_dimension("picture_choice") == "vocabulary_mastery"
    assert exercise_types.mastery_dimension("dialogue_cloze") == "grammar_mastery"
    assert exercise_types.mastery_dimension("shadow") == "pronunciation_mastery"
    assert exercise_types.mastery_dimension("comprehension") == "reading_mastery"
    # comprehension flips to listening when the modality is audio.
    assert exercise_types.mastery_dimension("comprehension", "listen") == "listening_mastery"


def test_scoring_targets():
    assert exercise_types.scoring_target("dictation") == "exact_match"
    assert exercise_types.scoring_target("shadow") == "gop>=0.80"
    assert exercise_types.scoring_target("comprehension") == "comprehension_match"


def test_dimension_to_section():
    assert exercise_types.dimension_to_section("listening_mastery") == "listening"
    assert exercise_types.dimension_to_section("reading_mastery") == "reading"
    assert exercise_types.dimension_to_section("vocabulary_mastery") == "vocabulary"
    assert exercise_types.dimension_to_section("grammar_mastery") == "grammar"
    assert exercise_types.dimension_to_section("pronunciation_mastery") == "pronunciation"
    assert exercise_types.dimension_to_section("listening") == "listening"
    assert exercise_types.dimension_key("vocabulary_mastery") == "vocabulary"
    assert exercise_types.dimension_key("sentence_structure_mastery") == "grammar"


def test_attach_metadata_stamps_target_and_dimension():
    ex = exercise_types.attach_metadata({"type": "dictation", "answer": "γεια"})
    assert ex["scoring_target"] == "exact_match"
    assert ex["mastery_dimension"] == "listening_mastery"
    teach = exercise_types.attach_metadata({"type": "learn", "greek": "γεια"})
    assert "scoring_target" not in teach and "mastery_dimension" not in teach


# ── Dictation scorer (accent tolerance) ──────────────────────

def test_score_dictation_is_accent_tolerant():
    assert exercise_types.score_dictation("γεια", "γειά")["score"] == 100.0  # accent differs
    assert exercise_types.score_dictation("  ΚΑΛΗΜΕΡΑ ", "καλημέρα")["score"] == 100.0  # case/space
    assert exercise_types.score_dictation("νερο", "ψωμί")["score"] == 0.0
    assert exercise_types.score_dictation("", "γεια")["score"] == 0.0
    # A grammar variant is accepted (accusative ένα(ν)).
    assert exercise_types.score_dictation("ενα", "έναν", variants=["ένα"])["score"] == 100.0


# ── Score endpoint routes to the right dimension ─────────────

def test_score_endpoint_dictation(client):
    resp = client.post("/api/exercise/score", json={"type": "dictation", "response": "γειά", "answer": "γεια"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["score"] == 100.0 and data["correct"] is True
    assert data["mastery_dimension"] == "listening_mastery"
    assert data["scoring_target"] == "exact_match"


# ── Woven into node lessons with correct metadata ────────────

def test_new_concept_seeds_input_types():
    ex = build_node_exercises("lesson", "Greetings & Intros", CURRICULUM, shape="new_concept")
    types = {e["type"] for e in ex}
    assert {"dictation", "match_pairs", "picture_choice"} <= types
    for e in ex:
        if e["type"] in ("dictation", "match_pairs", "picture_choice"):
            assert e.get("mastery_dimension")
            assert e.get("scoring_target")


def test_consolidation_and_reviews_use_dictation_and_match_pairs():
    ex = build_node_exercises("review", "Grammar & Vocab Review", CURRICULUM, shape="consolidation")
    types = {e["type"] for e in ex}
    assert "match_pairs" in types and "dictation" in types


def test_story_uses_comprehension_and_conversation_uses_cloze_and_shadow():
    story = build_node_exercises("lesson", "Greetings & Intros", CURRICULUM, shape="story")
    assert any(e["type"] == "comprehension" for e in story)
    convo = build_node_exercises("conversation_challenge", "At the Café", CURRICULUM, shape="conversation_heavy")
    types = {e["type"] for e in convo}
    assert "dialogue_cloze" in types and "shadow" in types


def test_curated_cafe_nodes_have_distinct_surface_prompts():
    vocab = build_node_exercises(
        "vocabulary", "Café & Food Words", CURRICULUM,
        unit_id="A1-U02", node_key="A1-U02-0",
    )
    lesson = build_node_exercises(
        "lesson", "Ordering at a Café", CURRICULUM,
        unit_id="A1-U02", node_key="A1-U02-1",
    )
    builder = build_node_exercises(
        "sentence_builder", "Accusative Orders", CURRICULUM,
        unit_id="A1-U02", node_key="A1-U02-2",
    )

    from pipeline.curated_lessons import CURATED_EXERCISE_VERSION
    assert {e["_curated_generation_version"] for e in vocab + lesson + builder} == {CURATED_EXERCISE_VERSION}
    assert len({e["type"] for e in vocab}) >= 8
    assert len({e["type"] for e in lesson}) >= 8
    assert len({e["type"] for e in builder}) >= 7

    def promptish(exercises):
        return {
            str(e.get("prompt") or e.get("greek") or "")
            for e in exercises
            if str(e.get("prompt") or e.get("greek") or "").strip()
        }

    assert not (promptish(vocab) & promptish(lesson) & promptish(builder))
    surfaces = " ".join(str(e) for e in vocab + lesson + builder)
    assert "τσάι" in surfaces
    assert "χυμό πορτοκάλι" in surfaces


def test_checkpoint_lessons_include_dictation():
    ex = build_node_exercises("checkpoint", "Unit Checkpoint", CURRICULUM)
    assert any(e["type"] == "dictation" for e in ex)


def test_low_floor_session_uses_match_pairs():
    from pipeline import retention
    ex = retention.build_quick_exercises(CURRICULUM, due_words=[], limit=4)
    assert any(e["type"] == "match_pairs" for e in ex)
    assert all(e.get("mastery_dimension") for e in ex)


# ── Validation accepts new types; rejects malformed ones ─────

def test_validation_accepts_new_types_and_rejects_malformed():
    good = build_node_exercises("lesson", "Greetings & Intros", CURRICULUM, shape="new_concept")
    assert lesson_shapes.validate_lesson(good, "new_concept")[0] is True

    base = [{"type": "learn", "greek": "γεια"},
            {"type": "choose_meaning", "answer": "hi", "choices": ["hi", "no"]}]
    assert lesson_shapes.validate_lesson(base + [{"type": "match_pairs", "pairs": [{"greek": "x", "english": "y"}]}], "consolidation")[0] is False
    assert lesson_shapes.validate_lesson(base + [{"type": "dictation"}], "consolidation")[0] is False
    assert lesson_shapes.validate_lesson(base + [{"type": "comprehension", "answer": "hi"}], "consolidation")[0] is False
