"""In-memory, write-through Home snapshot (Mastery Engine §12).

The Home payload (current level, milestone readiness, weak concepts, due-review
count, Study Next pick, daily plan, greeting) is a *derived* view over the
attempt / mastery_* tables. It is:

- **Deterministic** — built purely by ranking over the tables. No LLM, ever.
- **Computed on write** — recomputed when an attempt is recorded, not on read.
- **Served from memory** — a module-level singleton, hydrated once at startup.
- **Rebuildable** — `build_snapshot` can reconstruct it from the tables alone,
  so the cache is never authoritative.

Invariant: reading Home must never trigger an LLM call or per-request
aggregation. `get_snapshot()` returns the cached dict directly.
"""
from __future__ import annotations

import json
import threading
from datetime import datetime, timezone

from database import (
    get_due_words,
    list_home_questions,
    read_learner_state,
    save_home_question,
    write_learner_state,
)
from pipeline.curriculum_engine import current_progress, get_daily_plan
from pipeline.home import QUESTION_BANK, _fallback_question

_LOCK = threading.RLock()
_SNAPSHOT: dict | None = None


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def _load_curriculum() -> dict:
    """Load curriculum from disk without importing main (avoids a cycle)."""
    from config import settings

    with open(settings.data_path, "r", encoding="utf-8") as f:
        return json.load(f)


def _recommended_practice(section_cards: list[dict]) -> dict:
    """Deterministic Study Next pick — same ranking as current_recommendations,
    but augmented with dimension weights, interleaving, session context, and a
    structured reason object (Phase 6)."""
    if not section_cards:
        return {
            "title": "Start A1 practice",
            "concept_tag": "a1.lessons.greetings",
            "section_key": "lessons",
            "route": "/tutor",
            "reason": {"primary": "No progress yet — begin with greetings.",
                       "secondary": "", "evidence": {}},
            "source": "progress_engine",
        }
    next_section = next((s for s in section_cards if s["progress"] < 80), section_cards[0])
    rec = next_section.get("recommended_next_lesson") or {}
    result = {
        "title": rec.get("label") or "Start A1 practice",
        "concept_tag": rec.get("concept_tag") or "a1.lessons.greetings",
        "section_key": next_section["key"],
        "route": rec.get("route") or "/tutor",
        "reason": "Chosen from weak, review-due, or not-yet-started current-level concepts.",
        "source": "progress_engine",
    }
    # Augment with structured reason (Phase 6).
    try:
        from pipeline.study_next import build_reason, dimension_weights as study_weights
        dw = study_weights()
        result["dimension_weights"] = dw
        result["reason"] = build_reason({
            "concept_tag": result["concept_tag"],
            "title": result["title"],
            "dimension": next_section.get("key") or "vocabulary",
        })
    except Exception as exc:  # pragma: no cover - defensive
        print(f"[learner_state] study next augmentation skipped: {exc}")
    return result


def make_greeting() -> dict:
    """Mint a fresh DETERMINISTIC greeting question (no LLM) and persist it so the
    answer flow has a stable id. Used at hydrate/rebuild and explicit refresh."""
    asked = list_home_questions(limit=20)
    asked_texts = [
        (item.get("question") or "").strip()
        for item in asked
        if item.get("question")
    ]
    q = _fallback_question(asked_texts)
    saved = save_home_question(
        q["question"], q.get("question_en", ""), q.get("category", "general")
    )
    return {
        "id": saved["id"],
        "question": saved["question"],
        "question_en": saved["question_en"],
        "category": saved["category"],
        "source": "fallback",
    }


def build_snapshot(curriculum: dict | None = None, *, greeting: dict | None = None) -> dict:
    """Reconstruct the full Home payload from the tables. Deterministic, no LLM.

    `current_progress` is computed exactly once here (the old read path ran it
    up to three times per Home load)."""
    curriculum = curriculum or _load_curriculum()
    progress = current_progress(curriculum)
    snapshot = dict(progress)
    snapshot["recommended_practice"] = _recommended_practice(progress.get("section_cards") or [])
    snapshot["daily_plan"] = get_daily_plan(curriculum)
    due_count = len(get_due_words())
    try:
        from pipeline.study_next import capped_due_words
        due_words, deferred = capped_due_words()
        due_count = len(due_words)
        snapshot["due_deferred"] = deferred
    except Exception:  # pragma: no cover - defensive
        pass
    snapshot["due_count"] = due_count
    snapshot["greeting"] = greeting or make_greeting()
    # Adaptive Progression Engine diagnostics (Phases E/F). These are derived
    # from durable tables and never call an LLM. They do not replace Study Next
    # yet; they make the controller's current target visible to the app.
    try:
        from pipeline import need, progression
        snapshot["learning_needs"] = need.ranked_needs(limit=8)
        action = progression.next_action()
        snapshot["progression"] = {
            "frontier": progression.mastery_frontier(),
            "next_action": action,
            "lesson_slots": progression.lesson_slots(action=action),
        }
    except Exception as exc:  # pragma: no cover - defensive
        print(f"[learner_state] progression diagnostics skipped: {exc}")
        snapshot.setdefault("learning_needs", [])
        snapshot.setdefault("progression", None)
    # Low-floor companion to Study Next + the humane retention layer (Phase 2).
    # Both are deterministic; a failure here must never break Home.
    # Study Next picks a lesson shape from deterministic learner state (Phase 3).
    try:
        from pipeline import lesson_shapes
        rec = snapshot.get("recommended_practice")
        if isinstance(rec, dict):
            sig = lesson_shapes.signals_from_snapshot(snapshot)
            rec["lesson_shape"], rec["shape_reason"] = lesson_shapes.pick_shape("lesson", sig)
    except Exception as exc:  # pragma: no cover - defensive
        print(f"[learner_state] shape annotation skipped: {exc}")
    try:
        from pipeline import retention
        snapshot["quick_pick"] = retention.build_quick_pick({
            "review_due": snapshot.get("review_due"),
            "weak_concepts": snapshot.get("weak_concepts"),
            "recommended_practice": snapshot.get("recommended_practice"),
        })
        snapshot["retention"] = retention.build_block(
            due_count=due_count,
            weak_concepts=snapshot.get("weak_concepts") or [],
            level=snapshot.get("level") or "A1",
        )
    except Exception as exc:  # pragma: no cover - defensive
        print(f"[learner_state] retention block skipped: {exc}")
        snapshot.setdefault("quick_pick", None)
        snapshot.setdefault("retention", None)
    snapshot["generated_at"] = _now_iso()
    snapshot["source"] = "snapshot"
    return snapshot


def recompute_and_store(curriculum: dict | None = None, *, keep_greeting: bool = True) -> dict:
    """Rebuild the snapshot from tables, persist it, and swap the singleton.

    `keep_greeting` carries the existing greeting forward (so recording an
    attempt doesn't mint a new greeting row on every write)."""
    global _SNAPSHOT
    with _LOCK:
        carry = None
        if keep_greeting and _SNAPSHOT and _SNAPSHOT.get("greeting"):
            carry = _SNAPSHOT["greeting"]
        snapshot = build_snapshot(curriculum, greeting=carry)
        write_learner_state(snapshot)
        _SNAPSHOT = snapshot
        return snapshot


def hydrate(curriculum: dict | None = None) -> dict:
    """Startup hydration: load the persisted snapshot into memory. If missing or
    stale (different day than its daily plan), rebuild once and persist."""
    global _SNAPSHOT
    with _LOCK:
        persisted = read_learner_state()
        if persisted and not _is_stale(persisted):
            _SNAPSHOT = persisted
            return _SNAPSHOT
        # Missing or stale → rebuild from tables (keeps a stored greeting if any).
        greeting = persisted.get("greeting") if persisted else None
        snapshot = build_snapshot(curriculum, greeting=greeting)
        write_learner_state(snapshot)
        _SNAPSHOT = snapshot
        return _SNAPSHOT


def _is_stale(snapshot: dict) -> bool:
    """The snapshot is stale if its daily plan is for an earlier day, or if it
    predates a derived Home block added by a later app upgrade."""
    from datetime import date

    plan_date = (snapshot.get("daily_plan") or {}).get("date")
    if plan_date != date.today().isoformat():
        return True
    if "quick_pick" not in snapshot or "retention" not in snapshot:
        return True
    rec = snapshot.get("recommended_practice") or {}
    return not (rec.get("lesson_shape") and rec.get("shape_reason"))


def get_snapshot(curriculum: dict | None = None) -> dict:
    """Return the in-memory Home payload. Hydrates lazily on first use (and if a
    day has rolled over since the cached snapshot was built)."""
    global _SNAPSHOT
    with _LOCK:
        if _SNAPSHOT is None or _is_stale(_SNAPSHOT):
            return hydrate(curriculum)
        return _SNAPSHOT


def on_attempt_recorded(curriculum: dict | None = None) -> None:
    """Compute-on-write hook: refresh the snapshot after an attempt is persisted.

    Never raises — the tables remain the source of truth even if this fails."""
    try:
        recompute_and_store(curriculum, keep_greeting=True)
    except Exception as exc:  # pragma: no cover - defensive
        print(f"[learner_state] snapshot refresh skipped: {exc}")


def refresh_greeting() -> dict:
    """Mint a new deterministic greeting and fold it into the snapshot."""
    global _SNAPSHOT
    with _LOCK:
        greeting = make_greeting()
        snapshot = get_snapshot()
        snapshot = dict(snapshot)
        snapshot["greeting"] = greeting
        write_learner_state(snapshot)
        _SNAPSHOT = snapshot
        return greeting


# ──────────────────────────────────────────────
# Greeting classification (Phase 7)
# ──────────────────────────────────────────────

_GREETING_STATES: dict[str, list[str]] = {
    "energetic": ["excited", "great", "good", "wonderful", "fantastic", "ready", "motivated"],
    "neutral": ["ok", "fine", "okay", "alright", "well", "not bad", "so so"],
    "tired": ["tired", "sleepy", "exhausted", "drained", "fatigued", "worn out"],
    "busy": ["busy", "rushed", "hurried", "in a hurry", "no time", "quick"],
    "curious": ["curious", "learning", "eager", "want to learn", "interested"],
    "frustrated": ["frustrated", "stuck", "struggling", "hard", "difficult", "confused"],
}


def classify_greeting(answer: str) -> str:
    """Classify the learner's greeting answer into a small set of emotional
    states.  Lightweight keyword matching, no LLM.

    Returns one of: energetic, neutral, tired, busy, curious, frustrated."""
    text = (answer or "").strip().lower()
    if not text:
        return "neutral"
    best = "neutral"
    best_len = 0
    for state, keywords in _GREETING_STATES.items():
        for kw in keywords:
            if kw in text and len(kw) > best_len:
                best = state
                best_len = len(kw)
    return best


def save_greeting_state(answer: str) -> str:
    """Classify the greeting and persist it as the last session's context
    state so Study Next can nudge recommendations."""
    state = classify_greeting(answer)
    try:
        from database import save_session_context, last_session_context
        prev = last_session_context() or {}
        save_session_context(
            practiced_concepts=prev.get("practiced_concepts") or [],
            dimensions=prev.get("dimensions") or {},
            length_seconds=prev.get("length_seconds") or 0,
            greeting_state=state,
        )
    except Exception as exc:  # pragma: no cover - defensive
        print(f"[learner_state] greeting state save skipped: {exc}")
    return state
