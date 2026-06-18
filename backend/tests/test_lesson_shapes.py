"""Tests for lesson shapes (Phase 3) — selection, shape-aware pass condition,
shape-aware validation, and that each shape's body builds and validates."""
import pytest

from pipeline import lesson_shapes
from pipeline.media import build_node_exercises


CURRICULUM = {
    "vocabulary": {
        "greetings": [
            {"greek": "γεια", "english": "hi", "level": "A1"},
            {"greek": "καλημέρα", "english": "good morning", "level": "A1"},
            {"greek": "ευχαριστώ", "english": "thank you", "level": "A1"},
            {"greek": "παρακαλώ", "english": "please", "level": "A1"},
            {"greek": "αντίο", "english": "goodbye", "level": "A1"},
            {"greek": "ναι", "english": "yes", "level": "A1"},
        ],
    },
    "sentences": [
        {"greek": "Γεια σου, τι κάνεις;", "english": "Hi, how are you?"},
        {"greek": "Καλημέρα, ευχαριστώ πολύ.", "english": "Good morning, thank you very much."},
    ],
}


# ── Selection ────────────────────────────────────────────────

def test_pick_shape_by_kind():
    assert lesson_shapes.pick_shape("conversation_challenge", {})[0] == "conversation_heavy"
    assert lesson_shapes.pick_shape("boss_challenge", {})[0] == "conversation_heavy"
    assert lesson_shapes.pick_shape("review", {})[0] == "consolidation"


def test_pick_shape_by_signals():
    assert lesson_shapes.pick_shape("lesson", {"near_checkpoint": True})[0] == "conversation_heavy"
    assert lesson_shapes.pick_shape("lesson", {"weak_count": 4})[0] == "consolidation"
    assert lesson_shapes.pick_shape("lesson", {"low_input_variety": True})[0] == "story"
    shape, reason = lesson_shapes.pick_shape("lesson", {})
    assert shape == "new_concept" and reason


def test_every_pick_has_a_one_line_reason():
    for kind in ("lesson", "vocabulary", "pronunciation", "conversation_challenge", "review"):
        _, reason = lesson_shapes.pick_shape(kind, {})
        assert isinstance(reason, str) and 0 < len(reason) <= 120


def test_signals_from_snapshot():
    sig = lesson_shapes.signals_from_snapshot(
        {"weak_concepts": [{}, {}, {}], "due_count": 0, "overall_progress": 40}, near_checkpoint=True)
    assert sig["weak_count"] == 3 and sig["near_checkpoint"] is True


# ── Pass condition (still mastery-gated, spoken where appropriate) ──

def test_pass_condition_is_shape_aware():
    story = lesson_shapes.pass_condition("story", "lesson")
    assert story["includes_spoken"] is False and story["gop_target"] is None
    convo = lesson_shapes.pass_condition("conversation_heavy", "conversation_challenge")
    assert convo["includes_spoken"] is True and convo["gop_target"] == 0.80
    # A non-spoken node kind never gets a spoken gate even on a spoken shape.
    vocab = lesson_shapes.pass_condition("new_concept", "vocabulary")
    assert vocab["includes_spoken"] is False
    assert all(lesson_shapes.pass_condition(s, "lesson")["min_exercises_correct"] >= 6 for s in lesson_shapes.SHAPES)


# ── Validation (replaces "exactly 10"; still rejects malformed) ──

def test_validate_accepts_each_shape_body():
    for kind, shape in [
        ("lesson", "new_concept"),
        ("lesson", "consolidation"),
        ("lesson", "story"),
        ("conversation_challenge", "conversation_heavy"),
    ]:
        ex = build_node_exercises(kind, "Greetings & Intros", CURRICULUM, shape=shape)
        ok, errors = lesson_shapes.validate_lesson(ex, shape)
        assert ok, f"{shape} body invalid: {errors}"


def test_validate_rejects_malformed_nodes():
    assert lesson_shapes.validate_lesson([], "new_concept")[0] is False
    assert lesson_shapes.validate_lesson([{"type": "learn", "greek": "γεια"}], "new_concept")[0] is False  # no scored
    # Choice exercise missing its answer/choices.
    bad = [{"type": "learn", "greek": "γεια"}, {"type": "choose_meaning", "prompt": "γεια"}]
    assert lesson_shapes.validate_lesson(bad, "consolidation")[0] is False
    # Conversation shape without a spoken step.
    no_speak = [{"type": "learn", "greek": "γεια"},
                {"type": "choose_meaning", "answer": "hi", "choices": ["hi", "no"]}]
    assert lesson_shapes.validate_lesson(no_speak, "conversation_heavy")[0] is False
    assert lesson_shapes.validate_lesson([{"type": "learn"}], "no_such_shape")[0] is False


# ── Bodies differ per shape (kills the one-template fatigue) ──

def test_story_leads_with_an_input_passage_and_no_gated_mic():
    ex = build_node_exercises("lesson", "Greetings & Intros", CURRICULUM, shape="story")
    assert ex[0]["type"] == "learn" and ex[0].get("story") is True
    assert all(e["type"] != "speak" for e in ex)  # lower spoken requirement


def test_conversation_shape_has_an_extended_spoken_core():
    ex = build_node_exercises("conversation_challenge", "At the Café", CURRICULUM, shape="conversation_heavy")
    assert sum(1 for e in ex if e["type"] == "speak") >= 3


def test_consolidation_teaches_lighter_than_new_concept():
    full = build_node_exercises("lesson", "Greetings & Intros", CURRICULUM, shape="new_concept")
    light = build_node_exercises("lesson", "Greetings & Intros", CURRICULUM, shape="consolidation")
    full_learns = sum(1 for e in full if e["type"] == "learn")
    light_learns = sum(1 for e in light if e["type"] == "learn")
    assert light_learns < full_learns


def test_default_shape_preserves_existing_behavior():
    # No shape arg → kind-default. Speaking kind still gets speak + learn steps.
    ex = build_node_exercises("pronunciation", "Greetings & Intros", CURRICULUM)
    assert any(e["type"] == "speak" for e in ex)
    assert any(e["type"] == "learn" for e in ex)
