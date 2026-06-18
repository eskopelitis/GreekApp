"""Home greeting questions for the talking avatar.

Generates a fresh Greek question to ask the learner on each visit, avoiding
recently-asked questions, and personalised to their progress. Falls back to a
deterministic rotating bank when the configured AI provider is unavailable.
"""
import json
import random

from pipeline.llm_client import LLMTask, llm_source
from pipeline.practice_generator import _call_lm_json


# Deterministic fallback bank. Each item is (greek, english, category).
QUESTION_BANK = [
    ("Πώς είσαι σήμερα;", "How are you today?", "greetings"),
    ("Τι έκανες χθες;", "What did you do yesterday?", "verbs"),
    ("Ποιο είναι το αγαπημένο σου φαγητό;", "What is your favourite food?", "food"),
    ("Πόσο χρονών είσαι;", "How old are you?", "numbers"),
    ("Από πού είσαι;", "Where are you from?", "travel"),
    ("Τι χρώμα σου αρέσει;", "What colour do you like?", "colors"),
    ("Έχεις αδέλφια;", "Do you have siblings?", "family"),
    ("Τι ώρα ξύπνησες;", "What time did you wake up?", "numbers"),
    ("Πού θέλεις να ταξιδέψεις;", "Where do you want to travel?", "travel"),
    ("Τι κάνεις τα Σαββατοκύριακα;", "What do you do on weekends?", "verbs"),
    ("Ποια είναι η αγαπημένη σου εποχή;", "What is your favourite season?", "adjectives"),
    ("Τι ήπιες το πρωί;", "What did you drink this morning?", "food"),
    ("Πώς πας στη δουλειά;", "How do you get to work?", "travel"),
    ("Τι μουσική σου αρέσει;", "What music do you like?", "general"),
    ("Πόσες γλώσσες μιλάς;", "How many languages do you speak?", "numbers"),
]


def generate_home_question(progress: dict, asked_history: list) -> dict:
    """Return a fresh greeting question {question, question_en, category}."""
    asked_texts = [
        (item.get("question") or "").strip()
        for item in (asked_history or [])
        if item.get("question")
    ]

    try:
        result = _generate_with_lm(progress, asked_texts)
        if result and result.get("question"):
            return result
    except Exception as exc:  # pragma: no cover - network/parse guard
        print(f"[home] LM question fallback: {exc}")

    return _fallback_question(asked_texts)


def _generate_with_lm(progress: dict, asked_texts: list) -> dict:
    context = {
        "recently_asked": asked_texts[:12],
        "learner": {
            "total_sessions": progress.get("total_sessions", 0),
            "avg_score": progress.get("avg_score", 0),
            "weak_categories": [
                r.get("category")
                for r in (progress.get("by_category") or [])
                if r.get("category")
            ][:5],
        },
    }
    prompt = f"""You are a warm Modern Greek tutor greeting a learner who just opened the app.
Ask ONE short, friendly question in simple Modern Greek to start a conversation.

Context (do NOT repeat any recently asked question):
{json.dumps(context, ensure_ascii=False, indent=2)}

Rules:
- The question must be NEW and different from every recently_asked item.
- Keep it short and answerable by a beginner (A1-A2).
- Prefer a topic from the learner's weak categories when sensible.

Return strict JSON only:
{{"question": "Greek question", "question_en": "English translation", "category": "one category word"}}"""

    raw = _call_lm_json(
        prompt,
        max_tokens=200,
        temperature=0.9,
        task_type=LLMTask.UI_MICROCOPY,
    )
    question = str(raw.get("question") or "").strip()[:200]
    if not question:
        raise ValueError("empty question")
    # Reject near-duplicates of recently asked questions.
    if any(question == prev for prev in asked_texts):
        raise ValueError("duplicate question")
    return {
        "question": question,
        "question_en": str(raw.get("question_en") or "").strip()[:200],
        "category": str(raw.get("category") or "general").strip()[:40] or "general",
        "source": llm_source(),
    }


def _fallback_question(asked_texts: list) -> dict:
    recent = set(asked_texts[:len(QUESTION_BANK) - 1])
    pool = [q for q in QUESTION_BANK if q[0] not in recent] or QUESTION_BANK
    greek, english, category = random.choice(pool)
    return {
        "question": greek,
        "question_en": english,
        "category": category,
        "source": "fallback",
    }
