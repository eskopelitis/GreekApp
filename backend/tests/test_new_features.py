"""Tests for the conversation / adaptive-practice / home-greeting additions.

These exercise the new DB helpers and the LM-backed generators' deterministic
fallbacks (LM Studio is assumed unavailable in CI), so they must never hit the
network and must always return well-formed data.
"""
import json
from pathlib import Path

import pytest

import database
from config import settings


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    db_file = tmp_path / "test_new.db"
    monkeypatch.setattr(settings, "database_path", str(db_file))
    database.init_db()
    return str(db_file)


@pytest.fixture
def curriculum():
    with open(settings.data_path, "r", encoding="utf-8") as f:
        return json.load(f)


# ── DB: schema ────────────────────────────────────────────

def test_new_tables_created(temp_db):
    conn = database.get_db()
    names = {r["name"] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    conn.close()
    assert {"home_questions", "generated_items", "scenarios",
            "conversations", "conversation_turns"} <= names


# ── DB: home questions ────────────────────────────────────

def test_home_question_roundtrip(temp_db):
    saved = database.save_home_question("Πώς είσαι;", "How are you?", "greetings")
    assert saved["id"]
    database.answer_home_question(saved["id"], "Καλά")
    rows = database.list_home_questions()
    assert rows[0]["answer"] == "Καλά"


# ── DB: generated items ───────────────────────────────────

def test_generated_items_filter_and_bump(temp_db):
    database.save_generated_item("word", "καφές", category="food")
    database.save_generated_item("sentence", "Θέλω καφέ.", category="sentence")
    words = database.list_generated_items(kind="word")
    assert len(words) == 1 and words[0]["greek"] == "καφές"
    database.bump_generated_item(words[0]["id"], 91.0)
    again = database.list_generated_items(kind="word")
    assert again[0]["times_practiced"] == 1
    assert again[0]["best_score"] == 91.0


# ── DB: conversations ─────────────────────────────────────

def test_conversation_lifecycle(temp_db):
    convo = database.create_conversation(None, "Test chat", persona="Eleni")
    cid = convo["id"]
    database.add_turn(cid, "bot", text_el="Γεια!", text_en="Hi!")
    database.add_turn(cid, "user", text_el="Γεια σου", heard="Γεια σου", pron_score=88.0)
    full = database.get_conversation(cid)
    assert len(full["turns"]) == 2
    assert full["turns"][1]["pron_score"] == 88.0
    finished = database.finish_conversation(cid, 88.0, {"summary": "ok"})
    assert finished["status"] == "finished"
    assert finished["report"]["summary"] == "ok"


# ── Generators: fallbacks never crash and are well-formed ──

def test_home_question_fallback_is_fresh(monkeypatch):
    from pipeline import home
    monkeypatch.setattr(home, "_call_lm_json", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("offline")))
    asked = [{"question": q[0]} for q in home.QUESTION_BANK[:3]]
    out = home.generate_home_question({"by_category": []}, asked)
    assert out["question"] and out["source"] == "fallback"
    assert out["question"] not in [a["question"] for a in asked]


def test_scenarios_fallback(monkeypatch):
    from pipeline import conversation
    monkeypatch.setattr(conversation, "_call_lm_json", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("offline")))
    scens = conversation.generate_scenarios({"by_category": []}, [], count=3)
    assert len(scens) == 3
    assert all(s.get("title") and s.get("opening_line_el") for s in scens)


def test_reply_and_report_fallback(monkeypatch):
    from pipeline import conversation
    monkeypatch.setattr(conversation, "_call_lm_json", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("offline")))
    r = conversation.reply({"persona": "Eleni", "level": "A1"}, [], {"by_category": []})
    assert r["text_el"]
    turns = [{"role": "user", "heard": "Γεια", "pron_score": 80},
             {"role": "bot", "text_el": "Ωραία"}]
    rep = conversation.report(turns, [80], {})
    assert rep["overall_pronunciation"] == 80
    assert rep["summary_el"] and rep["summary_en"]
    assert isinstance(rep["strengths"], list)
    assert "grammar_corrections" in rep and "targets" in rep


def test_obsidian_writer(tmp_path, monkeypatch):
    from pipeline import obsidian
    monkeypatch.setattr(settings, "obsidian_vault_path", str(tmp_path))
    monkeypatch.setattr(settings, "obsidian_subfolder", "GreekTest")

    convo = {
        "scenario_title": "At the Kafeneio", "persona": "Eleni",
        "started_at": "2026-06-02 09:30:00", "overall_score": 82,
        "turns": [
            {"role": "bot", "text_el": "Καλημέρα!", "text_en": "Good morning!"},
            {"role": "user", "text_el": "Θέλω καφέ", "heard": "Θέλω καφέ",
             "pron_score": 82, "errors": [{"produced": "e", "expected": "a"}]},
        ],
    }
    report = {
        "overall_pronunciation": 82, "grammar_score": 70, "sentence_structure_score": 75,
        "vocabulary_range": "A2", "summary_el": "Καλή δουλειά.", "summary_en": "Good job.",
        "strengths": ["Clear vowels"], "weaknesses": ["Verb endings"],
        "grammar_corrections": [{"said": "θέλω καφέ", "better": "θα ήθελα έναν καφέ", "why": "politeness"}],
        "phrasing_notes": ["Use 'θα ήθελα' to be polite"], "targets": ["Drill accusative articles"],
    }
    report_path = obsidian.write_conversation_report(convo, report)
    assert report_path.endswith(".md")
    content = Path(report_path).read_text(encoding="utf-8")
    assert "Καλημέρα" in content
    assert "🔁 Prompt for a stronger model" in content
    assert "External analysis (paste here)" in content
    assert "[[Learner Profile]]" in content

    profile_path = obsidian.update_learner_profile(
        {"total_sessions": 3, "avg_score": 82, "streak_days": 2,
         "by_category": [{"category": "food"}], "top_phoneme_errors": [{"pattern": "e→a", "count": 4}]},
        [convo],
    )
    pcontent = Path(profile_path).read_text(encoding="utf-8")
    assert "Learner Profile" in pcontent
    assert "[[2026-06-02 0930 — At the Kafeneio]]" in pcontent


def test_generate_word_and_sentences_fallback(monkeypatch, curriculum):
    from pipeline import practice_generator as pg
    monkeypatch.setattr(pg, "_call_lm_json", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("offline")))
    word = pg.generate_word("food", "medium", exclude=[], in_sentence=False, curriculum=curriculum)
    assert word["greek"] and word["source"] == "fallback"
    sent = pg.generate_word("food", "medium", exclude=[], in_sentence=True, curriculum=curriculum)
    assert sent["sentence"]
    sentences = pg.generate_sentences("travel", "beginner", 3, curriculum)
    assert 1 <= len(sentences) <= 3
    assert all(s["greek"] for s in sentences)
