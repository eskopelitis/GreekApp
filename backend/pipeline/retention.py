"""Humane retention layer — streak, earned freezes, daily goal, nudges.

This is the thin habit layer from the Lessons & Retention upgrade (Phase 2). It is:

- **Deterministic** — pure ranking/date math over the `retention_state` table and
  the existing attempt/mastery tables. No LLM, ever.
- **Never punishing** — a missed day with an *earned* freeze does not reset the
  streak; mistakes never cost a streak. There is no lives/energy/XP/league.
- **Compute-on-write friendly** — `register_activity` is idempotent per calendar
  day, so it can be called from every activity chokepoint without double-counting.

Streak invariants:
- Activity on consecutive days grows the streak by 1.
- A gap of N missed days is covered by N earned freezes if available (streak is
  preserved and continues); otherwise the streak restarts at 1.
- Freezes are *earned* (granted at consistency landmarks), never bought, capped.
"""
from __future__ import annotations

from datetime import date

from database import (
    get_due_words,
    mastery_pool_stats,
    read_retention_state,
    write_retention_state,
)

# Streak landmarks worth recognizing (never childish; surfaced once each).
MILESTONES = [3, 7, 14, 30, 50, 75, 100, 150, 200, 365]
# Earn one freeze every N consecutive days, capped — "earned, not bought".
FREEZE_EARN_EVERY = 5
MAX_FREEZES = 3

DAILY_GOALS = {
    "quick": "Do one quick 2-minute session",
    "clear_due": "Clear your due reviews",
    "one_roleplay": "Finish one short roleplay",
    "full_lesson": "Complete one full lesson",
}
DEFAULT_GOAL = "clear_due"


def _today() -> date:
    return date.today()


def _default_state() -> dict:
    return {
        "streak_count": 0,
        "longest_streak": 0,
        "last_active_date": None,
        "freezes_available": 0,
        "freezes_earned_total": 0,
        "last_freeze_date": None,
        "milestones": [],
        "daily_goal": DEFAULT_GOAL,
        "today_event": {},
    }


def _parse(d: str | None) -> date | None:
    if not d:
        return None
    try:
        return date.fromisoformat(d)
    except (ValueError, TypeError):
        return None


def register_activity(today: date | None = None) -> dict:
    """Mark today as active and update the streak. Idempotent per calendar day:
    the first qualifying activity of the day computes the streak change and stores
    the resulting `today_event`; later calls the same day return that same event.

    Returns the day's event dict (callers may celebrate from it; the client should
    dedupe by `date`)."""
    today = today or _today()
    state = read_retention_state() or _default_state()
    last = _parse(state.get("last_active_date"))

    if last == today:
        # Already counted today — no further mutation. `changed` reflects *this*
        # call; the snapshot still carries the day's original event for celebration.
        return {**(state.get("today_event") or {}), "changed": False,
                "streak": int(state.get("streak_count") or 0), "date": today.isoformat()}

    prev_streak = int(state.get("streak_count") or 0)
    freezes = int(state.get("freezes_available") or 0)
    freezes_total = int(state.get("freezes_earned_total") or 0)
    last_freeze = state.get("last_freeze_date")
    milestones = list(state.get("milestones") or [])

    freeze_used = 0
    if last is None:
        new_streak = 1
    else:
        gap = (today - last).days
        if gap <= 0:
            # Clock skew / out-of-order date — treat as already active.
            return {**(state.get("today_event") or {}), "changed": False,
                    "streak": prev_streak, "date": today.isoformat()}
        missed = gap - 1
        if missed == 0:
            new_streak = prev_streak + 1
        elif freezes >= missed:
            freezes -= missed
            freeze_used = missed
            new_streak = prev_streak + 1
        else:
            new_streak = 1

    longest = max(int(state.get("longest_streak") or 0), new_streak)
    reset = new_streak == 1 and prev_streak > 1

    # Earn a freeze at each consistency landmark (only while the streak is growing).
    freeze_earned = 0
    if not reset and new_streak >= 1 and new_streak % FREEZE_EARN_EVERY == 0 and freezes < MAX_FREEZES:
        freezes += 1
        freezes_total += 1
        freeze_earned = 1
        last_freeze = today.isoformat()

    # Recognize a newly crossed milestone (at most one per +1 increment).
    new_milestone = None
    for m in MILESTONES:
        if new_streak >= m and m not in milestones:
            milestones.append(m)
            new_milestone = m

    event = {
        "changed": True,
        "streak": new_streak,
        "previous_streak": prev_streak,
        "freeze_used": freeze_used,
        "freeze_earned": freeze_earned,
        "freezes_available": freezes,
        "new_milestone": new_milestone,
        "date": today.isoformat(),
    }

    write_retention_state({
        "streak_count": new_streak,
        "longest_streak": longest,
        "last_active_date": today.isoformat(),
        "freezes_available": freezes,
        "freezes_earned_total": freezes_total,
        "last_freeze_date": last_freeze,
        "milestones": milestones,
        "daily_goal": state.get("daily_goal") or DEFAULT_GOAL,
        "today_event": event,
    })
    return event


def set_daily_goal(goal: str) -> dict:
    """Persist the learner's (mastery-based, never time/points) daily goal."""
    goal = goal if goal in DAILY_GOALS else DEFAULT_GOAL
    state = read_retention_state() or _default_state()
    state["daily_goal"] = goal
    write_retention_state(state)
    return {"daily_goal": goal, "label": DAILY_GOALS[goal]}


def _next_milestone(streak: int) -> int | None:
    return next((m for m in MILESTONES if m > streak), None)


def _nudge(streak: int, at_risk: bool, active_today: bool, due_count: int,
           weak: list, goal_met: bool) -> str:
    """One specific, useful, never-guilt nudge derived from deterministic state."""
    if at_risk and streak > 0:
        return f"Keep your {streak}-day streak — a 2-minute win locks it in."
    if due_count > 0:
        word = "word" if due_count == 1 else "words"
        return f"{due_count} {word} slip soon — 2 minutes keeps them."
    if weak:
        title = (weak[0].get("title") or "a weak concept").strip()
        return f"{title} is still shaky — a short repair will steady it."
    if not active_today:
        return "A quick 2-minute session keeps your momentum going."
    if goal_met:
        return "Today's goal is done — anything more is a bonus."
    return "You're on track. One small step keeps it rolling."


def build_block(due_count: int | None = None, weak_concepts: list | None = None,
                level: str = "A1", today: date | None = None) -> dict:
    """Build the ambient retention view embedded in the Home snapshot.

    Pure read — never mutates state, never calls an LLM. `today_event` is carried
    through for live milestone/freeze celebration (the client dedupes by date)."""
    today = today or _today()
    state = read_retention_state() or _default_state()
    weak_concepts = weak_concepts or []
    if due_count is None:
        try:
            due_count = len(get_due_words())
        except Exception:
            due_count = 0

    last = _parse(state.get("last_active_date"))
    active_today = last == today
    at_risk = (last is not None) and ((today - last).days == 1)
    streak = int(state.get("streak_count") or 0)
    goal = state.get("daily_goal") or DEFAULT_GOAL

    if goal == "clear_due":
        goal_met = due_count == 0 and active_today
    else:  # quick / one_roleplay / full_lesson → any qualifying activity today
        goal_met = active_today

    event = dict(state.get("today_event") or {})
    if event.get("date") != today.isoformat():
        event = {}  # yesterday's event is not a celebration for today

    return {
        "streak": streak,
        "longest_streak": int(state.get("longest_streak") or 0),
        "freezes_available": int(state.get("freezes_available") or 0),
        "freezes_earned_total": int(state.get("freezes_earned_total") or 0),
        "active_today": active_today,
        "at_risk": at_risk,
        "daily_goal": goal,
        "daily_goal_label": DAILY_GOALS.get(goal, DAILY_GOALS[DEFAULT_GOAL]),
        "goal_met_today": goal_met,
        "milestones_reached": list(state.get("milestones") or []),
        "next_milestone": _next_milestone(streak),
        "today_event": event,
        "nudge": _nudge(streak, at_risk, active_today, due_count, weak_concepts, goal_met),
        "pool": mastery_pool_stats(level),
    }


def build_quick_pick(progress: dict, due_words: list | None = None) -> dict:
    """The low-floor companion to Study Next — a ~2-minute action that still
    counts toward the streak and the mastery pool. Prefers rescuing due reviews,
    then a weak concept, then a light warm-up on the next focus."""
    review_due = (progress or {}).get("review_due") or []
    weak = (progress or {}).get("weak_concepts") or []
    rec = (progress or {}).get("recommended_practice") or {}

    if review_due:
        n = len(review_due)
        target = review_due[0]
        return {
            "mode": "quick",
            "estimated_minutes": 2,
            "kind": "review",
            "title": f"Rescue {n} due review{'s' if n != 1 else ''}",
            "concept_tag": target.get("concept_tag") or rec.get("concept_tag") or "a1.review.due",
            "section_key": target.get("section_key") or "vocabulary",
            "reason": "Two minutes to keep words from slipping.",
        }
    if weak:
        target = weak[0]
        return {
            "mode": "quick",
            "estimated_minutes": 2,
            "kind": "warmup",
            "title": f"2-minute {target.get('title') or 'warm-up'}",
            "concept_tag": target.get("concept_tag") or "a1.vocabulary.warmup",
            "section_key": target.get("section_key") or "vocabulary",
            "reason": "A short, low-pressure pass on a shaky spot.",
        }
    return {
        "mode": "quick",
        "estimated_minutes": 2,
        "kind": "warmup",
        "title": "2-minute warm-up",
        "concept_tag": rec.get("concept_tag") or "a1.lessons.greetings",
        "section_key": rec.get("section_key") or "lessons",
        "reason": "A quick win to keep the streak alive.",
    }


def build_quick_exercises(curriculum: dict, due_words: list | None = None,
                          limit: int = 4) -> list:
    """A tiny, deterministic recognition set for the low-floor session. Reuses
    due-review words first (so the session also clears the SR queue), then
    curriculum vocabulary. Never gated; never calls an LLM."""
    pool: list[dict] = []
    for w in (due_words or []):
        greek = (w.get("greek") or w.get("word") or "").strip()
        english = (w.get("english") or "").strip()
        if greek and english:
            pool.append({"greek": greek, "english": english})

    if len(pool) < limit:
        for items in (curriculum or {}).get("vocabulary", {}).values():
            for e in items or []:
                greek = (e.get("greek") or e.get("word") or "").strip()
                english = (e.get("english") or e.get("english_meaning") or "").strip()
                if greek and english and not any(p["greek"] == greek for p in pool):
                    pool.append({"greek": greek, "english": english})
                if len(pool) >= max(limit + 6, 8):
                    break
            if len(pool) >= max(limit + 6, 8):
                break

    targets = pool[:limit]
    exercises = []
    # match_pairs doubles as the low-floor warm-up (Phase 4) when we have enough
    # pairs; it routes to vocabulary_mastery just like the rest of the session.
    if len(pool) >= 3:
        exercises.append({
            "type": "match_pairs",
            "prompt": "Match each word to its meaning",
            "pairs": [{"greek": p["greek"], "english": p["english"]} for p in pool[:4]],
        })
    all_en = [p["english"] for p in pool]
    for i, item in enumerate(targets):
        distractors = [e for e in all_en if e != item["english"]][:3]
        choices = [item["english"], *distractors]
        # Rotate so the answer is not always first.
        shift = i % max(1, len(choices))
        choices = choices[shift:] + choices[:shift]
        exercises.append({
            "type": "choose_meaning",
            "greek": item["greek"],
            "english": item["english"],
            "prompt": item["greek"],
            "answer": item["english"],
            "choices": choices,
        })
    from pipeline import exercise_types
    return [exercise_types.attach_metadata(e) for e in exercises]
