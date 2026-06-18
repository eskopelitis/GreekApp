"""Compact CEFR curriculum progress, recommendations, remediation, and checks.

This layer deliberately works from the curated JSON curriculum and SQLite
attempt/progress tables. It never sends raw Obsidian notes or full curriculum
markdown to the frontend or to an AI provider.
"""
from __future__ import annotations

import hashlib
import json
from datetime import date, datetime, timedelta
from typing import Any

from database import (
    get_concept_mastery,
    get_db,
    get_due_words,
    get_progress_stats,
    save_generated_practice,
    update_concept_mastery,
)
from pipeline import exercise_types
from pipeline.llm_client import LLMTask, get_llm_status, llm_source, resolve_llm_route
from pipeline.practice_generator import generate_practice_lesson


CURRENT_LEVEL = "A1"
NEXT_LEVEL = {"A1": "A2", "A2": "B1", "B1": "B2", "B2": "C1", "C1": "C2", "C2": "C2"}

SECTION_DEFS = [
    ("milestones", "Can-Do Milestones", "conversation"),
    ("lessons", "Core Lesson Topics", "tutor"),
    ("grammar", "Grammar Essentials", "grammar"),
    ("vocabulary", "Vocabulary and Expressions", "vocabulary"),
    ("pronunciation", "Pronunciation Essentials", "lab"),
    ("speaking", "Speaking Practice", "conversation"),
    ("listening", "Listening Practice", "sentences"),
    ("reading", "Reading Practice", "sentences"),
    ("writing", "Writing Practice", "tutor"),
    ("exam", "Exam Readiness", "analytics"),
]

_REQUIRED_DIMENSIONS_BY_TYPE = {
    "vocabulary": ["vocabulary"],
    "grammar": ["grammar"],
    "pronunciation": ["pronunciation"],
    "listening": ["listening"],
    "reading": ["reading"],
    "speaking": ["speaking"],
    "writing": ["writing"],
    "milestones": ["speaking"],
    "lessons": ["vocabulary"],
    "mixed": ["vocabulary", "grammar"],
    "exam": ["vocabulary", "grammar", "pronunciation", "listening", "reading", "speaking", "writing"],
}
_GRADUATION_STABILITY_THRESHOLD = 1.0
_GRADUATION_MIN_ATTEMPTS = 3
_GRADUATION_RECENCY_DAYS = 14


def _slug(text: str) -> str:
    clean = "".join(ch.lower() if ch.isalnum() else "-" for ch in (text or ""))
    clean = "-".join(part for part in clean.split("-") if part)
    return clean[:64] or "concept"


def _word_item(item: dict) -> dict:
    return {
        "greek": str(item.get("greek") or "")[:160],
        "english": str(item.get("english") or item.get("english_meaning") or "")[:200],
        "ipa": str(item.get("ipa") or "")[:160],
        "transliteration": str(item.get("transliteration") or "")[:160],
    }


def build_catalog(curriculum: dict, level: str = CURRENT_LEVEL) -> dict[str, dict]:
    vocab = curriculum.get("vocabulary", {}) or {}
    phrases = curriculum.get("phrases", []) or []
    sentences = curriculum.get("sentences", []) or []
    grammar = curriculum.get("grammar", {}) or {}
    rules = curriculum.get("pronunciation_rules", []) or []
    alphabet = curriculum.get("alphabet", []) or []

    sections = {
        key: {
            "key": key,
            "title": title,
            "route": route,
            "concepts": [],
        }
        for key, title, route in SECTION_DEFS
    }

    milestone_specs = [
        ("greetings-introductions", "Greetings and introductions", phrases[:4]),
        ("directions-help", "Asking for directions and help", phrases[7:10]),
        ("food-ordering", "Basic food ordering", phrases[10:13]),
        ("identity-small-talk", "Names, origin, and small talk", phrases[0:7]),
    ]
    for slug, title, examples in milestone_specs:
        sections["milestones"]["concepts"].append(_concept(
            level, "milestones", slug, title,
            "Use short spoken exchanges for practical A1 situations.",
            examples, "speaking",
        ))

    for category, words in list(vocab.items())[:10]:
        examples = words[:5]
        sections["lessons"]["concepts"].append(_concept(
            level, "lessons", category, category.replace("_", " ").title(),
            f"Core A1 topic vocabulary and useful phrases for {category}.",
            examples, "mixed",
        ))
        sections["vocabulary"]["concepts"].append(_concept(
            level, "vocabulary", category, category.replace("_", " ").title(),
            f"Recognize and recall key {category} words.",
            examples, "vocabulary",
        ))

    for key, value in grammar.items():
        title = str(value.get("title") if isinstance(value, dict) else key).strip() or key
        examples = []
        if isinstance(value, dict):
            if value.get("example"):
                examples.append({"greek": value["example"], "english": title})
            for nested in value.values():
                if isinstance(nested, dict) and nested.get("example"):
                    examples.append({"greek": nested["example"], "english": title})
        sections["grammar"]["concepts"].append(_concept(
            level, "grammar", key, title,
            "Understand the form, role, and common beginner use.",
            examples[:5], "grammar",
        ))

    pron_examples = [{"greek": r.get("example", ""), "english": r.get("sound", "")} for r in rules[:8]]
    sections["pronunciation"]["concepts"].append(_concept(
        level, "pronunciation", "sound-rules", "Modern Greek sound rules",
        "Read common letter combinations with stable Modern Greek sounds.",
        pron_examples, "pronunciation",
    ))
    alphabet_examples = [{"greek": a.get("example_word", ""), "english": a.get("description", "")} for a in alphabet[:8]]
    sections["pronunciation"]["concepts"].append(_concept(
        level, "pronunciation", "alphabet-sounds", "Alphabet sound control",
        "Pronounce core letters without English-style aspiration or vowel drift.",
        alphabet_examples, "pronunciation",
    ))

    sections["speaking"]["concepts"].append(_concept(
        level, "speaking", "short-roleplay", "Short role-play replies",
        "Answer a simple prompt with one or two natural Greek sentences.",
        phrases[:6], "speaking",
    ))
    sections["listening"]["concepts"].append(_concept(
        level, "listening", "short-prompts", "Short prompt listening",
        "Hear a short A1 prompt and identify the requested response.",
        phrases[:6], "listening",
    ))
    sections["reading"]["concepts"].append(_concept(
        level, "reading", "short-sentences", "Short sentence reading",
        "Read a simple Greek sentence and understand its role words.",
        sentences[:6], "reading",
    ))
    sections["writing"]["concepts"].append(_concept(
        level, "writing", "guided-response", "Guided written response",
        "Write a short answer with the correct topic words and basic agreement.",
        phrases[:5], "writing",
    ))
    sections["exam"]["concepts"].append(_concept(
        level, "exam", "a1-check", "A1 readiness check",
        "Complete a balanced check across speaking, listening, reading, writing, grammar, vocabulary, and pronunciation.",
        sentences[:4] + phrases[:3], "mixed",
    ))

    return sections


def _concept(level: str, section: str, slug: str, title: str, description: str,
             examples: list | None, skill_type: str) -> dict:
    tag = f"{level.lower()}.{section}.{_slug(slug)}"
    cleaned_examples = []
    for item in examples or []:
        if isinstance(item, dict):
            cleaned_examples.append(_word_item(item))
    return {
        "concept_tag": tag,
        "level": level,
        "section_key": section,
        "title": title[:120],
        "description": description[:260],
        "skill_type": skill_type,
        "examples": cleaned_examples[:6],
        "criteria": [
            "Recognize the form or meaning in context.",
            "Use it correctly in a short A1 response.",
            "Score 80% or better across recent practice.",
        ],
        "route": _route_for_section(section),
    }


def _route_for_section(section: str) -> str:
    return {
        "grammar": "/grammar",
        "vocabulary": "/vocabulary",
        "pronunciation": "/lab",
        "speaking": "/conversation",
        "listening": "/sentences",
        "reading": "/sentences",
        "writing": "/tutor",
        "exam": "/analytics",
        "milestones": "/conversation",
        "lessons": "/tutor",
    }.get(section, "/tutor")


def _progress_rows() -> dict[str, dict]:
    conn = get_db()
    rows = conn.execute("SELECT * FROM concept_progress").fetchall()
    conn.close()
    return {row["concept_tag"]: dict(row) for row in rows}


def _recent_attempts(limit: int = 30, concept_tag: str | None = None) -> list[dict]:
    conn = get_db()
    if concept_tag:
        rows = conn.execute(
            "SELECT * FROM curriculum_attempts WHERE concept_tag = ? ORDER BY created_at DESC, id DESC LIMIT ?",
            (concept_tag, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM curriculum_attempts ORDER BY created_at DESC, id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    conn.close()
    out = []
    for row in rows:
        item = dict(row)
        try:
            item["phoneme_errors"] = json.loads(item.pop("phoneme_errors_json") or "[]")
        except json.JSONDecodeError:
            item["phoneme_errors"] = []
        item["mastered"] = bool(item.get("mastered"))
        out.append(item)
    return out


def _enrich_concept(concept: dict, row: dict | None, recent: list | None = None) -> dict:
    row = row or {}
    score = float(row.get("mastery_score") or 0)
    attempts = int(row.get("attempts") or 0)
    review_due = bool(row.get("review_due"))
    if attempts == 0:
        status = "not_started"
    elif review_due:
        status = "review_due"
    else:
        status = row.get("status") or ("mastered" if score >= 85 else "learning")
    return {
        **concept,
        "progress": round(score, 1),
        "status": status,
        "attempts": attempts,
        "mastered": status == "mastered",
        "learning": status in {"learning", "improving"},
        "weak": status == "weak",
        "review_due": review_due,
        "recent_improvement": row.get("recent_win") or "",
        "recent_mistake": row.get("recent_mistake") or "",
        "next_recommended_exercise": _recommended_exercise(concept, status),
        "recent_attempts": [
            {
                "score": a.get("score"),
                "skill_type": a.get("skill_type"),
                "created_at": a.get("created_at"),
                "correction": a.get("correction"),
            }
            for a in (recent or [])[:5]
        ],
    }


def _recommended_exercise(concept: dict, status: str) -> dict:
    if status in {"weak", "review_due"}:
        action = "Review weak concept"
    elif status == "mastered":
        action = "Extend with a harder example"
    else:
        action = "Practice next example"
    examples = concept.get("examples") or []
    return {
        "label": action,
        "concept_tag": concept["concept_tag"],
        "route": concept.get("route") or "/tutor",
        "sample": examples[0] if examples else {},
    }


def _section_summary(section: dict, progress_map: dict[str, dict]) -> dict:
    concepts = [_enrich_concept(c, progress_map.get(c["concept_tag"])) for c in section["concepts"]]
    count = max(1, len(concepts))
    progress = round(sum(c["progress"] for c in concepts) / count, 1)
    mastered = sum(1 for c in concepts if c["status"] == "mastered")
    learning = sum(1 for c in concepts if c["status"] in {"learning", "improving"})
    weak = sum(1 for c in concepts if c["status"] == "weak")
    due = sum(1 for c in concepts if c["review_due"])
    return {
        "key": section["key"],
        "title": section["title"],
        "route": section["route"],
        "progress": progress,
        "mastered_count": mastered,
        "learning_count": learning,
        "weak_count": weak,
        "review_due_count": due,
        "total_count": len(concepts),
        "status": "mastered" if progress >= 85 else "weak" if weak else "learning" if progress > 0 else "not_started",
        "criteria": [
            f"Master {section['title'].lower()} concepts.",
            "Keep weak/review-due concepts below two items.",
            "Complete recent practice at 80% or better.",
        ],
        "recommended_next_lesson": _first_recommendation(concepts),
        "recent_improvement": next((c["recent_improvement"] for c in concepts if c["recent_improvement"]), ""),
        "recent_mistake": next((c["recent_mistake"] for c in concepts if c["recent_mistake"]), ""),
        "concepts": concepts[:12],
    }


def _first_recommendation(concepts: list[dict]) -> dict:
    for status in ("weak", "review_due", "learning", "not_started"):
        match = next((c for c in concepts if c["status"] == status), None)
        if match:
            return match["next_recommended_exercise"]
    return concepts[0]["next_recommended_exercise"] if concepts else {}


def current_progress(curriculum: dict) -> dict:
    sections = build_catalog(curriculum)
    progress_map = _progress_rows()
    summaries = [_section_summary(section, progress_map) for section in sections.values()]
    overall = round(sum(s["progress"] for s in summaries) / max(1, len(summaries)), 1)
    weak_concepts = [
        c for s in summaries for c in s["concepts"]
        if c["status"] in {"weak", "review_due"}
    ][:8]
    review_due = [c for s in summaries for c in s["concepts"] if c["review_due"]][:8]
    missing = [
        f"{s['title']}: {s['recommended_next_lesson'].get('label', 'Practice next item')}"
        for s in summaries if s["progress"] < 80
    ]
    dimension_gates = _graduation_dimension_gates(sections, progress_map)
    missing = missing + dimension_gates["missing_requirements"]
    eligible = overall >= 80 and not weak_concepts and not review_due and not missing
    return {
        "level": CURRENT_LEVEL,
        "next_level": NEXT_LEVEL[CURRENT_LEVEL],
        "overall_progress": overall,
        "section_cards": [
            {k: v for k, v in s.items() if k != "concepts"}
            for s in summaries
        ],
        "weak_concepts": weak_concepts,
        "review_due": review_due,
        "graduation": {
            "current_level": CURRENT_LEVEL,
            "next_level": NEXT_LEVEL[CURRENT_LEVEL],
            "overall_readiness": overall,
            "eligible_to_graduate": eligible,
            "mastered_sections": [s["title"] for s in summaries if s["progress"] >= 80],
            "weak_sections": [s["title"] for s in summaries if s["weak_count"] > 0],
            "missing_requirements": missing,
            "dimension_gates": dimension_gates["gates"],
            "next_steps": missing[:4] or ["Attempt the level check."],
        },
        "recent_wins": _recent_messages(min_score=80),
        "recent_mistakes": _recent_messages(max_score=69),
        "status": "ok",
    }


def _recent_messages(min_score: float | None = None, max_score: float | None = None) -> list[str]:
    messages = []
    for a in _recent_attempts(limit=20):
        score = float(a.get("score") or 0)
        if min_score is not None and score < min_score:
            continue
        if max_score is not None and score > max_score:
            continue
        label = a.get("concept_tag", "").split(".")[-1].replace("-", " ")
        if min_score is not None:
            messages.append(f"{label}: {round(score)}%")
        else:
            messages.append(a.get("correction") or f"{label}: {round(score)}%")
        if len(messages) >= 5:
            break
    return messages


def current_recommendations(curriculum: dict) -> dict:
    progress = current_progress(curriculum)
    next_section = next((s for s in progress["section_cards"] if s["progress"] < 80), progress["section_cards"][0])
    rec = next_section.get("recommended_next_lesson") or {}
    result = {
        "level": CURRENT_LEVEL,
        "recommended_practice": {
            "title": rec.get("label") or "Start A1 practice",
            "concept_tag": rec.get("concept_tag") or "a1.lessons.greetings",
            "section_key": next_section["key"],
            "route": rec.get("route") or "/tutor",
            "reason": {
                "primary": "Chosen from weak, review-due, or not-yet-started current-level concepts.",
                "secondary": f"Current level: {CURRENT_LEVEL} — section {next_section['key']}",
                "evidence": {},
            },
            "provider": get_llm_status().get("provider"),
            "source": "progress_engine",
        },
        "weak_concepts": progress["weak_concepts"],
        "review_due": progress["review_due"],
        "daily_plan": get_daily_plan(curriculum),
        "status": "ok",
    }
    # Augment with dimension weights (Phase 6).
    try:
        from pipeline.study_next import dimension_weights, weakest_dimension
        dw = dimension_weights()
        result["dimension_weights"] = dw
        result["weakest_dimension"] = weakest_dimension()
    except Exception:  # pragma: no cover - defensive
        pass
    return result


def section_detail(curriculum: dict, section_key: str) -> dict:
    sections = build_catalog(curriculum)
    if section_key == "overview":
        return {"key": "overview", "title": "Overview", "items": current_progress(curriculum)["section_cards"]}
    if section_key not in sections:
        return {
            "key": section_key,
            "title": "Empty results",
            "items": [],
            "error": {"code": "empty_concept_results", "message": "No concepts found for this section."},
        }
    progress_map = _progress_rows()
    concepts = [
        _enrich_concept(c, progress_map.get(c["concept_tag"]), _recent_attempts(5, c["concept_tag"]))
        for c in sections[section_key]["concepts"]
    ]
    return {
        "key": section_key,
        "title": sections[section_key]["title"],
        "items": concepts,
        "provider": get_llm_status().get("provider"),
    }


def record_attempt(payload: dict) -> dict:
    score = _attempt_score(payload)
    concept_tag = str(payload.get("concept_tag") or "a1.lessons.general")[:160]
    section_key = str(payload.get("section_key") or _section_from_tag(concept_tag))[:60]
    level = str(payload.get("level") or CURRENT_LEVEL)[:8]
    mastered = score >= 85
    dimension = _dimension_from_payload(payload)
    source = str(payload.get("source") or "")[:40]
    source_id = str(payload.get("source_id") or "")[:120]
    audio_url = str(payload.get("audio_url") or "")[:400]
    phoneme_scores_json = _json_payload(payload.get("phoneme_scores") or payload.get("phoneme_scores_json"), {})
    mistakes_json = _json_payload(payload.get("mistakes") or payload.get("mistakes_json"), [])
    fsrs_state_before = payload.get("fsrs_state_before") or {}
    fsrs_state_after = payload.get("fsrs_state_after") or {}
    phoneme_errors = payload.get("phoneme_errors") or []
    if not isinstance(phoneme_errors, list):
        phoneme_errors = []
    is_production = _is_production_attempt(payload, dimension)
    if dimension:
        mastery_update = update_concept_mastery(
            concept_tag,
            dimension,
            score,
            is_production=is_production,
        )
        fsrs_state_before = mastery_update["state_before"]
        fsrs_state_after = mastery_update["state_after"]

    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO curriculum_attempts
        (greek, english, concept_tag, level, section_key, skill_type, dimension,
         source, source_id, user_answer, correct_answer, audio_url, score,
         pronunciation_score, grammar_score, sentence_structure_score,
         vocabulary_level, phoneme_errors_json, phoneme_scores_json,
         mistakes_json, time_spent_ms, fsrs_state_before, fsrs_state_after,
         correction, ai_feedback, provider, model, mastered)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        str(payload.get("greek") or "")[:400],
        str(payload.get("english") or "")[:400],
        concept_tag,
        level,
        section_key,
        str(payload.get("skill_type") or "mixed")[:60],
        dimension,
        source,
        source_id,
        str(payload.get("user_answer") or "")[:600],
        str(payload.get("correct_answer") or "")[:600],
        audio_url,
        score,
        _nullable_float(payload.get("pronunciation_score")),
        _nullable_float(payload.get("grammar_score")),
        _nullable_float(payload.get("sentence_structure_score")),
        str(payload.get("vocabulary_level") or "")[:20],
        json.dumps(phoneme_errors, ensure_ascii=False),
        phoneme_scores_json,
        mistakes_json,
        _nullable_int(payload.get("time_spent_ms")),
        _json_payload(fsrs_state_before, {}),
        _json_payload(fsrs_state_after, {}),
        str(payload.get("correction") or "")[:600],
        str(payload.get("ai_feedback") or "")[:800],
        str(payload.get("provider") or get_llm_status().get("provider") or "fallback")[:40],
        str(payload.get("model") or get_llm_status().get("model") or "")[:120],
        1 if mastered else 0,
    ))
    attempt_id = c.lastrowid
    recorded_mistakes = 0
    try:
        mistake_items = json.loads(mistakes_json or "[]")
    except json.JSONDecodeError:
        mistake_items = []
    if isinstance(mistake_items, list):
        for m in mistake_items:
            if not isinstance(m, dict):
                continue
            error_type = str(m.get("error_type") or m.get("type") or m.get("kind") or "unknown")[:40]
            severity = _nullable_float(m.get("severity"))
            if severity is None:
                severity = 0.5
            c.execute("""
                INSERT INTO mistakes
                (user_id, attempt_id, concept_tag, dimension, error_type,
                 expected_form, actual_form, phoneme, severity)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                str(m.get("user_id") or "default")[:40],
                attempt_id,
                str(m.get("concept_tag") or concept_tag)[:160],
                str(m.get("dimension") or dimension)[:40],
                error_type,
                str(m.get("expected_form") or m.get("expected") or m.get("correction") or "")[:200],
                str(m.get("actual_form") or m.get("actual") or m.get("user_answer") or "")[:200],
                str(m.get("phoneme") or "")[:20],
                max(0.0, min(1.0, float(severity))),
            ))
            recorded_mistakes += 1
    row = c.execute("SELECT * FROM concept_progress WHERE concept_tag = ?", (concept_tag,)).fetchone()
    attempts = int(row["attempts"]) + 1 if row else 1
    correct = int(row["correct_attempts"]) + (1 if score >= 75 else 0) if row else (1 if score >= 75 else 0)
    weak = int(row["weak_attempts"]) + (1 if score < 60 else 0) if row else (1 if score < 60 else 0)
    previous = float(row["mastery_score"] or 0) if row else 0.0
    dimension_mastery = _dimension_aggregate(concept_tag) if dimension else None
    mastery = dimension_mastery if dimension_mastery is not None else round((previous * max(0, attempts - 1) + score) / attempts, 1)
    status = "mastered" if mastery >= 85 and attempts >= 2 else "improving" if score >= 75 else "weak" if score < 60 else "learning"
    review_due = 1 if score < 70 else 0
    next_review = (date.today() + timedelta(days=1 if review_due else 4)).isoformat()
    title = str(payload.get("concept_title") or concept_tag.split(".")[-1].replace("-", " ").title())[:120]
    recent_mistake = str(payload.get("correction") or payload.get("ai_feedback") or "")[:260] if score < 75 else (row["recent_mistake"] if row else "")
    recent_win = f"{title}: {round(score)}%" if score >= 80 else (row["recent_win"] if row else "")
    c.execute("""
        INSERT INTO concept_progress
        (concept_tag, level, section_key, title, status, mastery_score, attempts,
         correct_attempts, weak_attempts, review_due, next_review, recent_mistake,
         recent_win, last_attempt_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
        ON CONFLICT(concept_tag) DO UPDATE SET
            level = excluded.level,
            section_key = excluded.section_key,
            title = excluded.title,
            status = excluded.status,
            mastery_score = excluded.mastery_score,
            attempts = excluded.attempts,
            correct_attempts = excluded.correct_attempts,
            weak_attempts = excluded.weak_attempts,
            review_due = excluded.review_due,
            next_review = excluded.next_review,
            recent_mistake = excluded.recent_mistake,
            recent_win = excluded.recent_win,
            last_attempt_at = datetime('now'),
            updated_at = datetime('now')
    """, (
        concept_tag, level, section_key, title, status, mastery, attempts,
        correct, weak, review_due, next_review, recent_mistake, recent_win,
    ))
    resolved_mistakes = 0
    if score >= 85 and is_production:
        rows = c.execute(
            """
            SELECT id FROM mistakes
            WHERE concept_tag = ?
              AND resolved = 0
              AND (dimension = ? OR dimension = '' OR ? = '')
            """,
            (concept_tag, dimension, dimension),
        ).fetchall()
        ids = [int(row["id"]) for row in rows]
        if ids:
            placeholders = ",".join("?" for _ in ids)
            c.execute(
                f"UPDATE mistakes SET resolved = 1, resolved_at = datetime('now') WHERE id IN ({placeholders})",
                ids,
            )
            resolved_mistakes = c.rowcount
    conn.commit()
    conn.close()
    # Any recorded attempt is a qualifying activity: mark the streak (idempotent
    # per day) before refreshing the snapshot so the snapshot reflects it. Guarded
    # so a retention failure never breaks attempt persistence.
    try:
        from pipeline import retention
        retention.register_activity()
    except Exception as exc:  # pragma: no cover - defensive
        print(f"[retention] streak update skipped: {exc}")
    # Compute-on-write: now that the attempt + mastery deltas are committed,
    # refresh the derived Home snapshot from the tables. Lazy import breaks the
    # learner_state <-> curriculum_engine cycle; never raises.
    from pipeline import learner_state
    learner_state.on_attempt_recorded()
    return {
        "id": attempt_id,
        "concept_tag": concept_tag,
        "score": score,
        "mastered": mastered,
        "status": status,
        "review_due": bool(review_due),
        "next_review": next_review,
        "dimension": dimension,
        "recorded_mistakes": recorded_mistakes,
        "resolved_mistakes": resolved_mistakes,
    }


def _attempt_score(payload: dict) -> float:
    candidates = [
        payload.get("score"),
        payload.get("pronunciation_score"),
        payload.get("grammar_score"),
        payload.get("sentence_structure_score"),
    ]
    for value in candidates:
        parsed = _nullable_float(value)
        if parsed is not None:
            return round(max(0.0, min(100.0, parsed)), 1)
    return 0.0


def _nullable_float(value: Any) -> float | None:
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _nullable_int(value: Any) -> int | None:
    try:
        if value is None or value == "":
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


def _json_payload(value: Any, default: Any) -> str:
    if value is None:
        value = default
    if isinstance(value, str):
        try:
            json.loads(value)
            return value
        except (TypeError, ValueError):
            value = default
    return json.dumps(value, ensure_ascii=False)


def _dimension_from_payload(payload: dict) -> str:
    for key in ("dimension", "mastery_dimension"):
        raw = payload.get(key)
        if raw:
            return exercise_types.dimension_key(str(raw))[:40]
    return ""


def _is_production_attempt(payload: dict, dimension: str) -> bool:
    if "is_production" in payload:
        return bool(payload.get("is_production"))
    if "production" in payload:
        return bool(payload.get("production"))
    skill = str(payload.get("skill_type") or "").strip().lower()
    source = str(payload.get("source") or "").strip().lower()
    if dimension in {"speaking", "writing", "pronunciation"}:
        return True
    return skill in {"speaking", "writing", "pronunciation", "conversation", "recall", "speak", "shadow"} or source == "conversation"


def _dimension_aggregate(concept_tag: str) -> float | None:
    rows = get_concept_mastery(concept_tag)
    weighted = []
    for row in rows.values():
        attempts = int(row.get("attempts") or 0)
        if attempts <= 0:
            continue
        weighted.append((float(row.get("last_score") or 0), attempts))
    if not weighted:
        return None
    total_weight = sum(weight for _, weight in weighted)
    return round(sum(score * weight for score, weight in weighted) / total_weight, 1)


def _section_from_tag(tag: str) -> str:
    parts = (tag or "").split(".")
    return parts[1] if len(parts) > 2 else "overview"


def _required_dimensions(concept_type: str) -> list[str]:
    key = exercise_types.dimension_key(concept_type)
    dims = _REQUIRED_DIMENSIONS_BY_TYPE.get(key) or _REQUIRED_DIMENSIONS_BY_TYPE.get(str(concept_type or "").lower())
    if dims:
        return dims
    if key in {"vocabulary", "grammar", "pronunciation", "listening", "reading", "speaking", "writing"}:
        return [key]
    return ["vocabulary"]


def _days_since(iso_value: str | None) -> int | None:
    if not iso_value:
        return None
    try:
        parsed = datetime.fromisoformat(str(iso_value))
    except (TypeError, ValueError):
        return None
    return (datetime.now(parsed.tzinfo) - parsed).days if parsed.tzinfo else (datetime.now() - parsed).days


def concept_graduation_status(concept_tag: str, concept_type: str) -> dict:
    """Return the multi-dimensional mastery gate for one concept."""
    required = _required_dimensions(concept_type)
    mastery = get_concept_mastery(concept_tag)
    dimensions = {}
    missing = []
    for dim in required:
        row = mastery.get(dim) or {}
        attempts = int(row.get("attempts") or 0)
        production_attempts = int(row.get("production_attempts") or 0)
        stability = float(row.get("stability") or 0)
        reviewed_days_ago = _days_since(row.get("last_review_at"))
        dim_missing = []
        if attempts < _GRADUATION_MIN_ATTEMPTS:
            dim_missing.append(f"{dim}: {_GRADUATION_MIN_ATTEMPTS - attempts} more attempts")
        if stability < _GRADUATION_STABILITY_THRESHOLD:
            dim_missing.append(f"{dim}: stability below threshold")
        if production_attempts < 1:
            dim_missing.append(f"{dim}: needs a production attempt")
        if reviewed_days_ago is None or reviewed_days_ago > _GRADUATION_RECENCY_DAYS:
            dim_missing.append(f"{dim}: needs recent practice")
        dimensions[dim] = {
            "attempts": attempts,
            "production_attempts": production_attempts,
            "stability": round(stability, 2),
            "last_review_at": row.get("last_review_at"),
            "reviewed_days_ago": reviewed_days_ago,
            "eligible": not dim_missing,
        }
        missing.extend(dim_missing)
    return {
        "concept_tag": concept_tag,
        "concept_type": concept_type,
        "required_dimensions": required,
        "eligible": not missing,
        "dimensions": dimensions,
        "missing_requirements": missing,
    }


def _graduation_dimension_gates(sections: dict[str, dict], progress_map: dict[str, dict]) -> dict:
    gates = []
    missing = []
    for section in sections.values():
        for concept in section.get("concepts") or []:
            tag = concept["concept_tag"]
            row = progress_map.get(tag) or {}
            if float(row.get("mastery_score") or 0) < 80:
                continue
            status = concept_graduation_status(tag, concept.get("section_key") or concept.get("skill_type") or "")
            gates.append({
                "concept_tag": tag,
                "title": concept.get("title") or tag,
                "eligible": status["eligible"],
                "required_dimensions": status["required_dimensions"],
                "dimensions": status["dimensions"],
            })
            if not status["eligible"] and status["missing_requirements"]:
                missing.append(f"{concept.get('title') or tag}: {status['missing_requirements'][0]}")
    return {"gates": gates[:12], "missing_requirements": missing[:8]}


def remediation(curriculum: dict, payload: dict) -> dict:
    concept_tag = str(payload.get("concept_tag") or "")[:160]
    section_key = str(payload.get("section_key") or _section_from_tag(concept_tag))[:60]
    concept = _find_concept(curriculum, concept_tag) or _fallback_concept(concept_tag, section_key)
    recent_mistake = str(payload.get("recent_mistake") or "")
    items = _remediation_items(concept, recent_mistake)
    source = "fallback"

    # Augment with mistake-driven items from the canonical mistakes table (Phase 7).
    # Unresolved mistakes for this concept become targeted repair items — the
    # learner practises their actual errors, not just a generic concept review.
    mistakes_used = 0
    minimal_pairs_used = 0
    try:
        from database import mistakes_by_concept
        from pipeline import minimal_pairs
        errs = mistakes_by_concept(concept_tag, limit=3)
        mistake_items = []
        substitutions = []
        for idx, m in enumerate(errs):
            if m.get("expected_form") and m.get("actual_form"):
                mistake_items.append({
                    "id": f"{concept_tag}:repair:{idx + 1}",
                    "type": "production",
                    "prompt": f"Try again: {m.get('expected_form', '')}",
                    "greek": m.get("expected_form", ""),
                    "english": f"Correct form (you wrote \"{m.get('actual_form', '')}\")",
                    "hint": f"Error type: {m.get('error_type', '')}. Try the correct form.",
                })
            if (
                m.get("dimension") == "pronunciation"
                or "phon" in str(m.get("error_type") or "").lower()
                or m.get("phoneme")
            ):
                if m.get("actual_form") or m.get("expected_form"):
                    substitutions.append((m.get("actual_form") or "", m.get("expected_form") or ""))
                if m.get("phoneme"):
                    parsed = minimal_pairs.parse_substitution(str(m.get("phoneme")))
                    if parsed:
                        substitutions.append(parsed)
        for attempt in _recent_attempts(limit=8, concept_tag=concept_tag):
            if str(attempt.get("dimension") or "") != "pronunciation":
                continue
            for err in attempt.get("phoneme_errors") or []:
                substitutions.append((err.get("produced") or "", err.get("expected") or ""))
        drill_items = minimal_pairs.build_drills(substitutions=substitutions, n=6)
        if mistake_items:
            items = mistake_items + items[:3]  # mistake items first, then concept items
            mistakes_used = len(mistake_items)
        if drill_items:
            items = drill_items + items[:4]
            minimal_pairs_used = len(drill_items)
            source = "minimal_pair"
    except Exception:  # pragma: no cover - defensive
        pass

    conn = get_db()
    conn.execute(
        "INSERT INTO remediation_queue (concept_tag, level, section_key, items_json, source) VALUES (?, ?, ?, ?, ?)",
        (concept["concept_tag"], CURRENT_LEVEL, section_key, json.dumps(items, ensure_ascii=False), source),
    )
    conn.commit()
    conn.close()
    return {
        "concept_tag": concept["concept_tag"],
        "section_key": section_key,
        "items": items,
        "source": source,
        "mistakes_used": mistakes_used,
        "minimal_pairs_used": minimal_pairs_used,
        "provider": get_llm_status().get("provider"),
        "model": get_llm_status().get("model"),
    }


def _find_concept(curriculum: dict, concept_tag: str) -> dict | None:
    for section in build_catalog(curriculum).values():
        for concept in section["concepts"]:
            if concept["concept_tag"] == concept_tag:
                return concept
    return None


def _fallback_concept(concept_tag: str, section_key: str) -> dict:
    return _concept(CURRENT_LEVEL, section_key or "lessons", concept_tag or "general", "Target concept", "Practice this current-level concept.", [], "mixed")


def _remediation_items(concept: dict, recent_mistake: str) -> list[dict]:
    examples = concept.get("examples") or [{"greek": concept["title"], "english": concept.get("description", "")}]
    items = []
    for idx in range(5):
        sample = examples[idx % len(examples)] if examples else {}
        greek = sample.get("greek") or concept["title"]
        english = sample.get("english") or concept.get("description", "")
        items.append({
            "id": f"{concept['concept_tag']}:review:{idx + 1}",
            "type": "review" if idx < 2 else "simpler_example" if idx == 2 else "production",
            "prompt": "Say or choose the Greek answer." if idx < 4 else "Use it in one short answer.",
            "greek": greek,
            "english": english,
            "answer": greek,
            "hint": recent_mistake[:160] if recent_mistake and idx == 0 else concept.get("description", ""),
        })
    return items


def get_daily_plan(curriculum: dict, refresh: bool = False) -> dict:
    today = date.today().isoformat()
    conn = get_db()
    if not refresh:
        row = conn.execute("SELECT * FROM daily_plans WHERE plan_date = ?", (today,)).fetchone()
        if row:
            conn.close()
            plan = json.loads(row["plan_json"] or "{}")
            return {**plan, "source": row["source"], "cached": True}
    progress = current_progress(curriculum)
    recs = progress["weak_concepts"][:2] or [
        {"title": "A1 greetings", "concept_tag": "a1.milestones.greetings-introductions"},
        {"title": "Short sentence reading", "concept_tag": "a1.reading.short-sentences"},
    ]
    steps = [
        f"Review {recs[0]['title']}.",
        "Practice five short current-level examples out loud.",
        "Complete one balanced A1 skill task.",
    ]
    if len(recs) > 1:
        steps[1] = f"Repair {recs[1]['title']} with five follow-up questions."
    plan = {
        "date": today,
        "level": CURRENT_LEVEL,
        "title": "Today's Greek Plan",
        "steps": steps,
        "based_on": {
            "weak_count": len(progress["weak_concepts"]),
            "review_due_count": len(progress["review_due"]),
            "missing_requirements": progress["graduation"]["missing_requirements"][:3],
        },
    }
    conn.execute("""
        INSERT INTO daily_plans (plan_date, level, plan_json, source, refreshed_at)
        VALUES (?, ?, ?, 'fallback', datetime('now'))
        ON CONFLICT(plan_date) DO UPDATE SET
            plan_json = excluded.plan_json,
            source = excluded.source,
            refreshed_at = datetime('now')
    """, (today, CURRENT_LEVEL, json.dumps(plan, ensure_ascii=False)))
    conn.commit()
    conn.close()
    return {**plan, "source": "fallback", "cached": False}


def start_lesson(curriculum: dict, payload: dict) -> dict:
    concept_tag = str(payload.get("concept_tag") or "a1.lessons.greetings")[:160]
    concept = _find_concept(curriculum, concept_tag) or _fallback_concept(concept_tag, _section_from_tag(concept_tag))
    cache_key = hashlib.sha1(f"{CURRENT_LEVEL}|{concept_tag}".encode("utf-8")).hexdigest()
    conn = get_db()
    row = conn.execute("SELECT * FROM generated_exercises WHERE cache_key = ?", (cache_key,)).fetchone()
    if row:
        lesson = json.loads(row["lesson_json"] or "{}")
        conn.close()
        return {"lesson": lesson, "cached": True, "source": row["source"], "provider": row["provider"], "model": row["model"]}
    conn.close()

    compact_curriculum = {"vocabulary": {concept["section_key"]: concept.get("examples", [])[:10]}}
    lesson = generate_practice_lesson(
        user_request=f"Practice {concept['title']}",
        category=concept["section_key"] if concept["section_key"] != "milestones" else "mixed",
        skill=concept.get("skill_type") or "mixed",
        difficulty="beginner",
        minutes=15,
        curriculum=compact_curriculum,
        progress=get_progress_stats(),
        due_words=get_due_words()[:8],
    )
    lesson["target_concept_tag"] = concept_tag
    lesson["target_concept_title"] = concept["title"]
    lesson["source"] = lesson.get("source") or llm_source()
    status = get_llm_status()
    route = resolve_llm_route(LLMTask.LESSON_GENERATION)
    conn = get_db()
    conn.execute("""
        INSERT INTO generated_exercises
        (cache_key, concept_tag, level, lesson_json, source, provider, model)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        cache_key, concept_tag, CURRENT_LEVEL, json.dumps(lesson, ensure_ascii=False),
        lesson.get("source") or "fallback",
        status.get("provider") or "fallback",
        route.model if status.get("provider") == "deepseek" else status.get("model") or "",
    ))
    conn.commit()
    conn.close()
    practice = save_generated_practice(lesson, concept["title"], concept["section_key"], concept.get("skill_type") or "mixed", "beginner")
    return {
        "lesson": lesson,
        "practice": practice,
        "cached": False,
        "source": lesson.get("source") or "fallback",
        "provider": status.get("provider"),
        "model": route.model if status.get("provider") == "deepseek" else status.get("model"),
    }


def start_level_check(curriculum: dict) -> dict:
    sections = build_catalog(curriculum)
    skills = [
        ("speaking", "Say a short answer to the prompt."),
        ("listening", "Listen and choose the matching meaning."),
        ("reading", "Read the Greek and identify the meaning."),
        ("writing", "Write a short answer in Greek."),
        ("grammar", "Choose the correct form."),
        ("vocabulary", "Recall the Greek word."),
        ("pronunciation", "Record the target clearly."),
    ]
    tasks = []
    for skill, prompt in skills:
        concept = (sections.get(skill) or sections["lessons"])["concepts"][0]
        sample = (concept.get("examples") or [{}])[0]
        tasks.append({
            "id": f"{skill}:{concept['concept_tag']}",
            "skill_type": skill,
            "concept_tag": concept["concept_tag"],
            "prompt": prompt,
            "greek": sample.get("greek") or concept["title"],
            "english": sample.get("english") or concept["description"],
            "expected": sample.get("greek") or concept["title"],
        })

    # Warm-up round (Phase 7): 2-3 easy items from the learner's strongest
    # dimension.  Scored but not counted toward the checkpoint result — they
    # activate prior knowledge and reduce test anxiety.
    warmup: list[dict] = []
    try:
        from pipeline.study_next import dimension_weights
        weights = dimension_weights()
        strongest = max(weights, key=weights.get) if weights else "vocabulary"
        progress_map = _progress_rows()
        mastered_tags = [
            tag for tag, row in progress_map.items()
            if float(row.get("mastery_score") or 0) >= 80
        ]
        warmup_skill = strongest if strongest in {"vocabulary", "grammar", "reading", "listening"} else "vocabulary"
        warmup_section = sections.get(warmup_skill) or sections["lessons"]
        warmup_concept = warmup_section["concepts"][0] if warmup_section["concepts"] else None
        if warmup_concept:
            sample = (warmup_concept.get("examples") or [{}])[0]
            for idx in range(2):
                warmup.append({
                    "id": f"warmup:{warmup_skill}:{idx}",
                    "skill_type": warmup_skill,
                    "concept_tag": warmup_concept["concept_tag"],
                    "prompt": f"Warm-up ({warmup_skill}): You know this well — just confirm it.",
                    "greek": sample.get("greek") or warmup_concept["title"],
                    "english": sample.get("english") or warmup_concept.get("description", ""),
                    "expected": sample.get("greek") or warmup_concept["title"],
                    "warmup": True,
                })
    except Exception as exc:  # pragma: no cover - defensive
        print(f"[level-check] warm-up skipped: {exc}")

    all_tasks = warmup + tasks
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO graduation_checks (level, next_level, tasks_json) VALUES (?, ?, ?)",
        (CURRENT_LEVEL, NEXT_LEVEL[CURRENT_LEVEL], json.dumps(all_tasks, ensure_ascii=False)),
    )
    check_id = cur.lastrowid
    conn.commit()
    conn.close()
    return {"id": check_id, "level": CURRENT_LEVEL, "next_level": NEXT_LEVEL[CURRENT_LEVEL],
            "tasks": all_tasks, "warmup_count": len(warmup)}


def submit_level_check(curriculum: dict, check_id: int, payload: dict) -> dict:
    responses = payload.get("responses") or []
    # Exclude warm-up items from scoring (they are marked warmup: True).
    scored = [r for r in responses if isinstance(r, dict) and not r.get("warmup")]
    scores = []
    spoken_pass = False
    for item in scored:
        score = _nullable_float(item.get("score"))
        if score is not None:
            scores.append(max(0.0, min(100.0, score)))
        if str(item.get("skill_type") or "").strip().lower() in {"speaking", "pronunciation"} and score is not None and score >= 85:
            spoken_pass = True
    avg = round(sum(scores) / len(scores), 1) if scores else 0.0
    progress = current_progress(curriculum)
    missing = list(progress["graduation"]["missing_requirements"])
    # Enforce 85% average + at least one spoken item (Phase 7 checkpoint gate).
    eligible = avg >= 85 and spoken_pass and not any(score < 70 for score in scores) and len(missing) == 0
    # Identify weak tags on fail for repair injection.
    weak_tags = [r.get("concept_tag") for r in scored if _nullable_float(r.get("score") or 0) is not None and _nullable_float(r.get("score") or 0) < 70]
    result = {
        "score": avg,
        "eligible_to_graduate": eligible,
        "spoken_pass": spoken_pass,
        "missing_requirements": missing,
        "weak_concepts": progress["weak_concepts"][:5],
        "weak_tags_on_fail": weak_tags[:8],
        "next_steps": missing[:4] or (
            ["Graduate to the next level."] if eligible
            else (["Repeat the weakest level-check task."] if not spoken_pass
                  else ["Review weak concepts before retrying."])
        ),
    }
    conn = get_db()
    conn.execute("""
        UPDATE graduation_checks
        SET status = 'completed', result_json = ?, eligible = ?, completed_at = datetime('now')
        WHERE id = ?
    """, (json.dumps(result, ensure_ascii=False), 1 if eligible else 0, check_id))
    conn.commit()
    conn.close()
    return result
