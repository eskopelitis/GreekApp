import json
import re
from collections import Counter
from typing import Any

from pipeline.llm_client import LLMTask, call_llm_text, llm_source


VALID_SKILLS = {"speaking", "listening", "pronunciation", "reading", "writing", "grammar", "mixed"}
VALID_DIFFICULTIES = {"beginner", "easy", "medium", "hard"}


def generate_practice_lesson(
    user_request: str,
    category: str,
    skill: str,
    difficulty: str,
    minutes: int,
    curriculum: dict,
    progress: dict,
    due_words: list,
) -> dict:
    """Generate a structured practice lesson using the configured LLM."""
    category = category or "mixed"
    skill = skill if skill in VALID_SKILLS else "mixed"
    difficulty = difficulty if difficulty in VALID_DIFFICULTIES else "beginner"
    minutes = max(5, min(int(minutes or 15), 60))

    prompt = _build_generation_prompt(
        user_request=user_request,
        category=category,
        skill=skill,
        difficulty=difficulty,
        minutes=minutes,
        curriculum=curriculum,
        progress=progress,
        due_words=due_words,
    )

    try:
        lesson = _call_lm_json(
            prompt,
            max_tokens=1800,
            temperature=0.55,
            task_type=LLMTask.LESSON_GENERATION,
        )
        lesson = _validate_lesson(lesson)
        lesson["source"] = llm_source()
        return lesson
    except Exception as exc:
        print(f"[practice_generator] LM generation fallback: {exc}")
        return fallback_practice_lesson(user_request, category, skill, difficulty, minutes, curriculum, progress, due_words)


def recommend_next_steps(curriculum: dict, progress: dict, due_words: list, generated_history: list | None = None) -> dict:
    """Recommend next steps from local learner history, using the LM when available."""
    generated_history = generated_history or []
    prompt = _build_recommendation_prompt(curriculum, progress, due_words, generated_history)

    try:
        result = _call_lm_json(
            prompt,
            max_tokens=1200,
            temperature=0.35,
            task_type=LLMTask.STUDY_NEXT,
        )
        result = _validate_recommendations(result)
        result["source"] = llm_source()
        return result
    except Exception as exc:
        print(f"[practice_generator] Recommendation fallback: {exc}")
        return fallback_recommendations(curriculum, progress, due_words, generated_history)


def fallback_practice_lesson(
    user_request: str,
    category: str,
    skill: str,
    difficulty: str,
    minutes: int,
    curriculum: dict,
    progress: dict,
    due_words: list,
) -> dict:
    vocab = curriculum.get("vocabulary", {})
    target_category = _choose_category(category, progress, due_words, vocab)
    target_words = _select_words(vocab, target_category, difficulty, 8)
    review_words = _normalize_due_words(due_words)[:5]
    lesson_words = target_words[:6]

    if not lesson_words and review_words:
        lesson_words = review_words[:6]

    title_focus = target_category.replace("_", " ").title()
    if skill != "mixed":
        title_focus = f"{skill.title()} - {title_focus}"

    drills = [
        {
            "type": "listen_repeat",
            "title": "Slow Echo",
            "instructions": "Listen once, then repeat each Greek item twice: first slowly, then at natural speed.",
            "items": [_word_item(w) for w in lesson_words[:5]],
        },
        {
            "type": "recall",
            "title": "English to Greek Recall",
            "instructions": "Cover the Greek, say the Greek from the English meaning, then reveal and self-score.",
            "items": [_word_item(w) for w in lesson_words[:6]],
        },
        {
            "type": "pronunciation",
            "title": "Pronunciation Focus",
            "instructions": _pronunciation_instruction(progress),
            "items": [_word_item(w) for w in lesson_words[:4]],
        },
        {
            "type": "dialogue",
            "title": "Tiny Conversation",
            "instructions": "Read both sides aloud, then replace one word with another word from the lesson.",
            "items": _dialogue_items(lesson_words),
        },
    ]

    if review_words:
        drills.insert(1, {
            "type": "review",
            "title": "Due Review Rescue",
            "instructions": "These are already in your spaced repetition queue. Say them before adding new words.",
            "items": [_word_item(w) for w in review_words],
        })

    return _validate_lesson({
        "title": f"{title_focus} Practice",
        "level": _difficulty_to_level(difficulty),
        "focus": user_request or f"Practice {target_category} with {skill} drills",
        "estimated_minutes": minutes,
        "target_categories": [target_category],
        "skills": [skill] if skill != "mixed" else ["speaking", "listening", "pronunciation"],
        "rationale": _fallback_rationale(progress, due_words, target_category),
        "new_words": [_word_item(w) for w in lesson_words[:6]],
        "review_words": [_word_item(w) for w in review_words],
        "drills": drills,
        "success_criteria": [
            "You can say every target word without looking at the transliteration.",
            "You can recall at least 4 words from English to Greek.",
            "You can perform the tiny conversation out loud once without stopping.",
        ],
        "tutor_notes": "Generated locally from your curriculum and progress. The AI provider was unavailable or returned invalid JSON, so this is the deterministic tutor plan.",
        "source": "fallback",
    })


def fallback_recommendations(curriculum: dict, progress: dict, due_words: list, generated_history: list | None = None) -> dict:
    vocab = curriculum.get("vocabulary", {})
    generated_history = generated_history or []
    due = _normalize_due_words(due_words)
    weakest_words = progress.get("weakest_words", [])[:5]
    weak_categories = _weak_categories(progress)
    top_errors = progress.get("top_phoneme_errors", [])[:3]
    target_category = weak_categories[0]["category"] if weak_categories else _choose_category("mixed", progress, due_words, vocab)

    reasons = []
    if due:
        reasons.append(f"{len(due)} review items are due.")
    if weakest_words:
        reasons.append("Your weakest words need another pass: " + ", ".join(w.get("word", "") for w in weakest_words[:3]))
    if top_errors:
        reasons.append("Recent pronunciation errors point to focused sound practice.")
    if not reasons:
        reasons.append("You have little recorded history, so the best next step is a balanced beginner session.")

    return {
        "summary": " ".join(reasons),
        "recommended_focus": target_category,
        "recommended_minutes": 20 if due or weakest_words else 15,
        "recommendations": [
            {
                "title": "Review Before New Material",
                "category": "review",
                "skill": "mixed",
                "priority": "high" if due else "medium",
                "reason": f"{len(due)} words are due now." if due else "Keeps older vocabulary from fading.",
                "action": "Run a due-review flashcard pass, then generate a short speaking drill.",
            },
            {
                "title": f"Strengthen {target_category.title()}",
                "category": target_category,
                "skill": "speaking",
                "priority": "high",
                "reason": "This category is under-practiced or scoring below your average.",
                "action": f"Generate a 20-minute {target_category} lesson with pronunciation and recall drills.",
            },
            {
                "title": "Pronunciation Repair",
                "category": "pronunciation",
                "skill": "pronunciation",
                "priority": "medium",
                "reason": _format_top_errors(top_errors),
                "action": "Use the Pronunciation Lab on 5 short words and repeat the lowest-scoring one.",
            },
        ],
        "evidence": {
            "due_count": len(due),
            "weakest_words": weakest_words,
            "weak_categories": weak_categories[:5],
            "top_phoneme_errors": top_errors,
            "generated_practices_seen": len(generated_history),
        },
        "source": "fallback",
    }


def _build_generation_prompt(
    user_request: str,
    category: str,
    skill: str,
    difficulty: str,
    minutes: int,
    curriculum: dict,
    progress: dict,
    due_words: list,
) -> str:
    vocab = curriculum.get("vocabulary", {})
    category_words = vocab.get(category, []) if category != "mixed" else _sample_vocab(vocab, 30)
    if not category_words:
        category_words = _sample_vocab(vocab, 30)

    context = {
        "available_categories": list(vocab.keys()),
        "selected_category": category,
        "selected_skill": skill,
        "difficulty": difficulty,
        "minutes": minutes,
        "user_request": user_request,
        "curriculum_words": category_words[:30],
        "due_words": _normalize_due_words(due_words)[:12],
        "progress": {
            "total_sessions": progress.get("total_sessions", 0),
            "avg_score": progress.get("avg_score", 0),
            "by_category": progress.get("by_category", []),
            "weakest_words": progress.get("weakest_words", []),
            "top_phoneme_errors": progress.get("top_phoneme_errors", []),
        },
    }

    return f"""You are a Modern Greek tutor inside a local learning app.
Generate ONE practice lesson as strict JSON. Use only words from the provided curriculum unless the user explicitly asks for a phrase needed for a scenario.

Learner context:
{json.dumps(context, ensure_ascii=False, indent=2)}

Return JSON only. No markdown. Required schema:
{{
  "title": "short lesson title",
  "level": "A0|A1|A2",
  "focus": "what the session trains",
  "estimated_minutes": {minutes},
  "target_categories": ["category"],
  "skills": ["speaking|listening|pronunciation|reading|writing|grammar"],
  "rationale": "one concise sentence based on the learner's progress/history",
  "new_words": [{{"greek":"...", "english":"...", "ipa":"...", "transliteration":"..."}}],
  "review_words": [{{"greek":"...", "english":"...", "ipa":"...", "transliteration":"..."}}],
  "drills": [
    {{
      "type": "listen_repeat|recall|pronunciation|dialogue|dictation|grammar|roleplay|review",
      "title": "drill title",
      "instructions": "what the learner should do",
      "items": [{{"greek":"...", "english":"...", "ipa":"...", "transliteration":"...", "prompt":"optional", "answer":"optional"}}]
    }}
  ],
  "success_criteria": ["observable success target"],
  "tutor_notes": "short coaching note"
}}

Rules:
- Keep the plan runnable in {minutes} minutes.
- Include 3 to 6 drills.
- Include Greek text, English meanings, and IPA where known.
- Prefer useful speech practice over trivia.
- Do not include explanations outside the JSON object."""


def _build_recommendation_prompt(curriculum: dict, progress: dict, due_words: list, generated_history: list) -> str:
    context = {
        "available_categories": list(curriculum.get("vocabulary", {}).keys()),
        "due_words": _normalize_due_words(due_words)[:20],
        "progress": progress,
        "recent_generated_practices": [
            {
                "title": item.get("title"),
                "category": item.get("category"),
                "skill": item.get("skill"),
                "completed": item.get("completed"),
            }
            for item in generated_history[:10]
        ],
    }
    return f"""You are a Modern Greek curriculum coach. Recommend the learner's next steps from their app history.

Data:
{json.dumps(context, ensure_ascii=False, indent=2)}

Return strict JSON only:
{{
  "summary": "short diagnosis",
  "recommended_focus": "category or skill",
  "recommended_minutes": 15,
  "recommendations": [
    {{
      "title": "specific next action",
      "category": "greetings|numbers|food|family|colors|verbs|travel|body|adjectives|pronunciation|review",
      "skill": "speaking|listening|pronunciation|reading|writing|grammar|mixed",
      "priority": "high|medium|low",
      "reason": "evidence-based reason",
      "action": "what to do in the app"
    }}
  ],
  "evidence": {{"due_count": 0, "weakest_words": [], "weak_categories": [], "top_phoneme_errors": []}}
}}

Use the learner's previous scores, due reviews, weak categories, and phoneme errors as your research base. No markdown."""


def _call_lm_json(
    prompt: str,
    max_tokens: int,
    temperature: float,
    task_type: LLMTask | str | None = None,
) -> dict:
    text = call_llm_text(
        prompt,
        max_tokens=max_tokens,
        temperature=temperature,
        task_type=task_type,
    )
    return _extract_json(text)


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?", "", text).strip()
        text = re.sub(r"```$", "", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def _validate_lesson(raw: dict) -> dict:
    if not isinstance(raw, dict):
        raise ValueError("lesson must be an object")

    lesson = {
        "title": str(raw.get("title") or "Generated Greek Practice")[:100],
        "level": str(raw.get("level") or "A1")[:8],
        "focus": str(raw.get("focus") or "Targeted Greek practice")[:220],
        "estimated_minutes": max(5, min(int(raw.get("estimated_minutes") or 15), 60)),
        "target_categories": _string_list(raw.get("target_categories"), ["mixed"])[:4],
        "skills": _string_list(raw.get("skills"), ["speaking", "pronunciation"])[:5],
        "rationale": str(raw.get("rationale") or "Built from your current curriculum and progress.")[:360],
        "new_words": [_clean_item(item) for item in (raw.get("new_words") or [])[:10] if isinstance(item, dict)],
        "review_words": [_clean_item(item) for item in (raw.get("review_words") or [])[:10] if isinstance(item, dict)],
        "drills": [],
        "success_criteria": _string_list(raw.get("success_criteria"), ["Complete every drill out loud."])[:5],
        "tutor_notes": str(raw.get("tutor_notes") or "")[:500],
        "source": raw.get("source") or "local_lm",
    }

    for drill in (raw.get("drills") or [])[:8]:
        if not isinstance(drill, dict):
            continue
        lesson["drills"].append({
            "type": str(drill.get("type") or "practice")[:40],
            "title": str(drill.get("title") or "Practice Drill")[:100],
            "instructions": str(drill.get("instructions") or "Practice each item aloud.")[:420],
            "items": [_clean_item(item) for item in (drill.get("items") or [])[:12] if isinstance(item, dict)],
        })

    if not lesson["drills"]:
        raise ValueError("lesson must include at least one drill")
    return lesson


def _validate_recommendations(raw: dict) -> dict:
    if not isinstance(raw, dict):
        raise ValueError("recommendations must be an object")
    recommendations = []
    for item in (raw.get("recommendations") or [])[:6]:
        if not isinstance(item, dict):
            continue
        recommendations.append({
            "title": str(item.get("title") or "Next Practice")[:100],
            "category": str(item.get("category") or "mixed")[:40],
            "skill": str(item.get("skill") or "mixed")[:40],
            "priority": str(item.get("priority") or "medium")[:20],
            "reason": str(item.get("reason") or "")[:300],
            "action": str(item.get("action") or "")[:300],
        })
    if not recommendations:
        raise ValueError("missing recommendations")
    return {
        "summary": str(raw.get("summary") or "Here is a sensible next step from your practice history.")[:500],
        "recommended_focus": str(raw.get("recommended_focus") or "mixed")[:80],
        "recommended_minutes": max(5, min(int(raw.get("recommended_minutes") or 15), 60)),
        "recommendations": recommendations,
        "evidence": raw.get("evidence") if isinstance(raw.get("evidence"), dict) else {},
        "source": raw.get("source") or "local_lm",
    }


def _clean_item(item: dict) -> dict:
    return {
        "greek": str(item.get("greek") or item.get("word") or "")[:120],
        "english": str(item.get("english") or "")[:160],
        "ipa": str(item.get("ipa") or "")[:120],
        "transliteration": str(item.get("transliteration") or "")[:120],
        "prompt": str(item.get("prompt") or "")[:260],
        "answer": str(item.get("answer") or "")[:260],
    }


def _string_list(value: Any, default: list[str]) -> list[str]:
    if not isinstance(value, list):
        return default
    cleaned = [str(v)[:120] for v in value if str(v).strip()]
    return cleaned or default


def _sample_vocab(vocab: dict, limit: int) -> list:
    words = []
    for _, items in vocab.items():
        words.extend(items[:4])
    return words[:limit]


def _select_words(vocab: dict, category: str, difficulty: str, limit: int) -> list:
    words = list(vocab.get(category, []))
    if not words:
        words = _sample_vocab(vocab, limit)
    max_diff = {"beginner": 1, "easy": 2, "medium": 3, "hard": 3}.get(difficulty, 2)
    easy_first = [w for w in words if int(w.get("difficulty", 1)) <= max_diff]
    return (easy_first or words)[:limit]


def _choose_category(category: str, progress: dict, due_words: list, vocab: dict) -> str:
    if category and category != "mixed" and category in vocab:
        return category
    due_categories = [w.get("category") for w in due_words if isinstance(w, dict) and w.get("category") in vocab]
    if due_categories:
        return Counter(due_categories).most_common(1)[0][0]
    weak = _weak_categories(progress)
    if weak and weak[0].get("category") in vocab:
        return weak[0]["category"]
    return next(iter(vocab.keys()), "greetings")


def _weak_categories(progress: dict) -> list:
    rows = progress.get("by_category") or []
    return sorted(
        [r for r in rows if r.get("category")],
        key=lambda r: (float(r.get("avg_score") or 0), -int(r.get("count") or 0)),
    )


def _normalize_due_words(due_words: list) -> list:
    normalized = []
    for item in due_words or []:
        if not isinstance(item, dict):
            continue
        normalized.append({
            "greek": item.get("greek") or item.get("word") or "",
            "english": item.get("english") or "",
            "ipa": item.get("ipa") or item.get("word_ipa") or "",
            "transliteration": item.get("transliteration") or "",
            "category": item.get("category") or "review",
        })
    return normalized


def _word_item(word: dict) -> dict:
    return {
        "greek": word.get("greek") or word.get("word") or "",
        "english": word.get("english") or "",
        "ipa": word.get("ipa") or word.get("word_ipa") or "",
        "transliteration": word.get("transliteration") or "",
    }


def _dialogue_items(words: list) -> list:
    first = _word_item(words[0]) if words else {"greek": "γεια", "english": "hi", "ipa": "ja", "transliteration": "ya"}
    second = _word_item(words[1]) if len(words) > 1 else {"greek": "παρακαλώ", "english": "please", "ipa": "parakalo", "transliteration": "parakalo"}
    return [
        {
            "greek": f"Γεια σου. {first['greek']}.",
            "english": f"Hi. {first['english']}.",
            "ipa": first.get("ipa", ""),
            "transliteration": first.get("transliteration", ""),
            "prompt": "Say the greeting and target word as one breath group.",
            "answer": first["greek"],
        },
        {
            "greek": f"{second['greek']}, παρακαλώ.",
            "english": f"{second['english']}, please.",
            "ipa": second.get("ipa", ""),
            "transliteration": second.get("transliteration", ""),
            "prompt": "Use this as a tiny cafe/travel sentence.",
            "answer": second["greek"],
        },
    ]


def _pronunciation_instruction(progress: dict) -> str:
    errors = progress.get("top_phoneme_errors") or []
    if errors:
        return f"Focus on your most frequent sound pattern: {errors[0].get('pattern')}. Say each word slowly, then at normal speed."
    return "Focus on clean vowels and stress. Say each item slowly, then repeat with natural rhythm."


def _fallback_rationale(progress: dict, due_words: list, category: str) -> str:
    if due_words:
        return f"This session mixes {category} practice with due review because your spaced repetition queue has items ready."
    if progress.get("total_sessions", 0):
        return f"This targets {category} using your current progress history and weakest-score patterns."
    return f"This starts with {category} because it is practical beginner material for fast speaking gains."


def _difficulty_to_level(difficulty: str) -> str:
    return {"beginner": "A0", "easy": "A1", "medium": "A1", "hard": "A2"}.get(difficulty, "A1")


def _format_top_errors(errors: list) -> str:
    if not errors:
        return "Pronunciation needs regular maintenance even when no error pattern dominates yet."
    return "Top recent sound pattern: " + ", ".join(e.get("pattern", "") for e in errors[:3])


# ──────────────────────────────────────────────
# Adaptive single-word + sentence generation
# ──────────────────────────────────────────────

def generate_word(category: str, difficulty: str, exclude: list, in_sentence: bool,
                  curriculum: dict) -> dict:
    """Generate ONE fresh practice item for the Pronunciation Lab.

    When `in_sentence` is True the item is a short Greek sentence that uses a
    word from the category; otherwise it is a single harder word. Falls back to
    the curriculum when the configured AI provider is unavailable.
    """
    category = category or "greetings"
    difficulty = difficulty if difficulty in VALID_DIFFICULTIES else "medium"
    exclude = [str(w) for w in (exclude or [])][:40]

    try:
        item = _generate_word_lm(category, difficulty, exclude, in_sentence, curriculum)
        if item and item.get("greek"):
            item["source"] = llm_source()
            return item
    except Exception as exc:
        print(f"[practice_generator] word fallback: {exc}")
    return _fallback_word(category, difficulty, exclude, in_sentence, curriculum)


def _generate_word_lm(category: str, difficulty: str, exclude: list, in_sentence: bool,
                      curriculum: dict) -> dict:
    vocab = curriculum.get("vocabulary", {})
    sample = [w.get("greek") for w in vocab.get(category, [])[:15] if w.get("greek")]
    mode = "a short, natural sentence (4-8 words) the learner can say aloud" if in_sentence \
        else "a single word or very short phrase"
    prompt = f"""You are a Modern Greek pronunciation coach choosing the next thing to practise.
Category: {category}. Target difficulty: {difficulty}.
The learner has already mastered these (do NOT reuse them): {json.dumps(exclude, ensure_ascii=False)}
Example words in this category: {json.dumps(sample, ensure_ascii=False)}

Give {mode} that is slightly harder than the mastered items, still useful and natural.

Return strict JSON only:
{{"greek": "Greek text", "english": "English meaning", "ipa": "IPA without slashes",
  "transliteration": "latin-letter pronunciation", "sentence": "{'same as greek if a sentence, else a short example sentence using it' }"}}
No markdown, JSON only."""

    raw = _call_lm_json(
        prompt,
        max_tokens=300,
        temperature=0.8,
        task_type=LLMTask.EXERCISE_GENERATION,
    )
    greek = str(raw.get("greek") or "").strip()
    if not greek:
        raise ValueError("empty word")
    if greek in exclude:
        raise ValueError("excluded word")
    return {
        "greek": greek[:160],
        "english": str(raw.get("english") or "").strip()[:200],
        "ipa": str(raw.get("ipa") or "").strip().strip("/")[:160],
        "transliteration": str(raw.get("transliteration") or "").strip()[:160],
        "sentence": str(raw.get("sentence") or "").strip()[:240],
        "category": category,
        "difficulty": difficulty,
    }


def _fallback_word(category: str, difficulty: str, exclude: list, in_sentence: bool,
                   curriculum: dict) -> dict:
    vocab = curriculum.get("vocabulary", {})
    words = [w for w in vocab.get(category, []) if w.get("greek") not in exclude]
    if not words:
        words = [w for w in _sample_vocab(vocab, 30) if w.get("greek") not in exclude]
    # Prefer harder items first when escalating difficulty.
    words.sort(key=lambda w: int(w.get("difficulty", 1)), reverse=(difficulty in {"medium", "hard"}))
    base = words[0] if words else {"greek": "ευχαριστώ", "english": "thank you",
                                   "ipa": "efxaristo", "transliteration": "efharisto"}
    item = {
        "greek": base.get("greek", ""),
        "english": base.get("english", ""),
        "ipa": base.get("ipa", ""),
        "transliteration": base.get("transliteration", ""),
        "sentence": "",
        "category": category,
        "difficulty": difficulty,
        "source": "fallback",
    }
    if in_sentence and item["greek"]:
        item["sentence"], phrase_en = _fallback_phrase_for_word(item, category)
        item["english"] = phrase_en
        item["ipa"] = ""
        item["transliteration"] = ""
    return item


def _fallback_phrase_for_word(item: dict, category: str) -> tuple[str, str]:
    """Natural-ish local phrase templates for the pronunciation phrase mode.

    The old fallback used "Θέλω {word}, παρακαλώ" for every category, which is
    useful for café nouns and nonsense for greetings or verbs.
    """
    greek = str(item.get("greek") or "").strip()
    english = str(item.get("english") or "").strip()
    lower = greek.lower()
    special = {
        "γεια": ("Γεια σου, πώς είσαι;", "Hi, how are you?"),
        "γεια σου": ("Γεια σου, πώς είσαι;", "Hi, how are you?"),
        "γεια σας": ("Γεια σας, τι κάνετε;", "Hello, how are you?"),
        "καλημέρα": ("Καλημέρα σας, τι κάνετε;", "Good morning, how are you?"),
        "καλησπέρα": ("Καλησπέρα σας, τι κάνετε;", "Good evening, how are you?"),
        "ευχαριστώ": ("Ευχαριστώ πολύ για τη βοήθεια.", "Thank you very much for the help."),
        "παρακαλώ": ("Ένα νερό, παρακαλώ.", "A water, please."),
        "συγγνώμη": ("Συγγνώμη, δεν καταλαβαίνω.", "Sorry, I do not understand."),
        "ναι": ("Ναι, είμαι καλά.", "Yes, I am fine."),
        "όχι": ("Όχι, ευχαριστώ.", "No, thank you."),
        "νερό": ("Ένα νερό, παρακαλώ.", "A water, please."),
        "καφές": ("Να πάρω έναν καφέ;", "Can I get a coffee?"),
        "ψωμί": ("Θέλω λίγο ψωμί.", "I want some bread."),
        "κρασί": ("Ένα ποτήρι κρασί, παρακαλώ.", "A glass of wine, please."),
        "ταξί": ("Χρειάζομαι ένα ταξί.", "I need a taxi."),
        "χάρτης": ("Έχετε έναν χάρτη;", "Do you have a map?"),
        "μητέρα": ("Αυτή είναι η μητέρα μου.", "This is my mother."),
        "πατέρας": ("Αυτός είναι ο πατέρας μου.", "This is my father."),
    }
    if lower in special:
        return special[lower]
    if category == "greetings":
        if " " in greek:
            return greek, english or greek
        return f"{greek.capitalize()}, τι κάνετε;", f"{english.capitalize() if english else greek}, how are you?"
    if category == "food":
        return f"Να πάρω {greek}, παρακαλώ;", f"Can I get {english or greek}, please?"
    if category == "numbers":
        return f"Ο αριθμός είναι {greek}.", f"The number is {english or greek}."
    if category == "family":
        return f"Μιλάω για {greek}.", f"I am talking about {english or greek}."
    if category == "travel":
        return f"Ψάχνω {greek}.", f"I am looking for {english or greek}."
    if category == "verbs":
        return f"Σήμερα {greek}.", f"Today: {english or greek}."
    return f"Λέω τη λέξη {greek}.", f"I say the word {english or greek}."


def generate_sentences(theme: str, difficulty: str, count: int, curriculum: dict) -> list:
    """Generate `count` fresh Greek practice sentences for the Sentences page."""
    count = max(1, min(int(count or 5), 10))
    difficulty = difficulty if difficulty in VALID_DIFFICULTIES else "beginner"
    theme = (theme or "everyday life").strip()[:120]

    try:
        sentences = _generate_sentences_lm(theme, difficulty, count, curriculum)
        if sentences:
            return sentences[:count]
    except Exception as exc:
        print(f"[practice_generator] sentences fallback: {exc}")
    return _fallback_sentences(theme, difficulty, count, curriculum)


def _generate_sentences_lm(theme: str, difficulty: str, count: int, curriculum: dict) -> list:
    prompt = f"""You are a Modern Greek tutor. Generate {count} short, natural Modern Greek
sentences about "{theme}" at {difficulty} level for a learner to read aloud and record.

Return strict JSON only:
{{"sentences": [
  {{"greek": "Greek sentence", "english": "English translation",
    "ipa": "IPA without slashes", "transliteration": "latin-letter pronunciation"}}
]}}
Rules: keep sentences short (4-9 words), useful, and natural. No markdown, JSON only."""

    raw = _call_lm_json(
        prompt,
        max_tokens=1200,
        temperature=0.75,
        task_type=LLMTask.EXERCISE_GENERATION,
    )
    out = []
    for item in (raw.get("sentences") or [])[:count]:
        if not isinstance(item, dict):
            continue
        greek = str(item.get("greek") or "").strip()
        if not greek:
            continue
        out.append({
            "greek": greek[:240],
            "english": str(item.get("english") or "").strip()[:240],
            "ipa": str(item.get("ipa") or "").strip().strip("/")[:240],
            "transliteration": str(item.get("transliteration") or "").strip()[:240],
            "difficulty": difficulty,
            "category": "sentence",
            "source": llm_source(),
        })
    if not out:
        raise ValueError("no sentences")
    return out


def _fallback_sentences(theme: str, difficulty: str, count: int, curriculum: dict) -> list:
    base = curriculum.get("sentences", [])
    out = []
    for item in base[:count]:
        if not isinstance(item, dict):
            continue
        greek = item.get("greek") or item.get("text") or ""
        if not greek:
            continue
        out.append({
            "greek": greek,
            "english": item.get("english") or item.get("translation") or "",
            "ipa": item.get("ipa") or "",
            "transliteration": item.get("transliteration") or "",
            "difficulty": difficulty,
            "category": "sentence",
            "source": "fallback",
        })
    if not out:
        out.append({
            "greek": "Καλημέρα, τι κάνεις;", "english": "Good morning, how are you?",
            "ipa": "", "transliteration": "kalimera, ti kanis?",
            "difficulty": difficulty, "category": "sentence", "source": "fallback",
        })
    return out[:count]
