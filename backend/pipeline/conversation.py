"""Conversational practice: scenario generation, bot replies, and end-of-session reports.

All three use the configured AI provider and degrade to deterministic fallbacks,
matching the pattern in practice_generator.py.
"""
import json
import random
import re

from pipeline.llm_client import LLMTask, llm_source
from pipeline.practice_generator import _call_lm_json, _extract_json, _string_list


PERSONAS = ["Eleni", "Andreas", "Maria", "Dimitris", "Niki"]

SCENARIO_BANK = [
    {
        "title": "At the Kafeneio",
        "description": "Order a coffee and a snack at a traditional Greek cafe.",
        "level": "A1", "category": "food", "persona": "Eleni",
        "opening_line_el": "Καλημέρα! Τι θα ήθελες να πιεις;",
        "opening_line_en": "Good morning! What would you like to drink?",
    },
    {
        "title": "Meeting a Neighbour",
        "description": "Introduce yourself to a friendly Greek neighbour.",
        "level": "A1", "category": "greetings", "persona": "Andreas",
        "opening_line_el": "Γεια σου! Είσαι καινούριος εδώ;",
        "opening_line_en": "Hi! Are you new here?",
    },
    {
        "title": "At the Bakery",
        "description": "Buy fresh bread and pastries at the local bakery.",
        "level": "A1", "category": "food", "persona": "Maria",
        "opening_line_el": "Καλημέρα! Τι ψωμί θέλεις σήμερα;",
        "opening_line_en": "Good morning! What bread would you like today?",
    },
    {
        "title": "Asking for Directions",
        "description": "Ask a passer-by how to get to the museum.",
        "level": "A2", "category": "travel", "persona": "Dimitris",
        "opening_line_el": "Συγγνώμη, χρειάζεσαι βοήθεια;",
        "opening_line_en": "Excuse me, do you need help?",
    },
    {
        "title": "At the Taverna",
        "description": "Order dinner for two at a seaside taverna.",
        "level": "A2", "category": "food", "persona": "Niki",
        "opening_line_el": "Καλησπέρα! Για πόσα άτομα;",
        "opening_line_en": "Good evening! For how many people?",
    },
    {
        "title": "Meeting the Family",
        "description": "Chat with a friend's family at a Sunday lunch.",
        "level": "A2", "category": "family", "persona": "Eleni",
        "opening_line_el": "Καλώς ήρθες! Πες μας για την οικογένειά σου.",
        "opening_line_en": "Welcome! Tell us about your family.",
    },
    {"title":"Airport Check-in","description":"Show your passport and ask for a window seat at the airline counter.","level":"A1","category":"travel","persona":"Maria","opening_line_el":"Καλημέρα σας! Το διαβατήριό σας, παρακαλώ.","opening_line_en":"Good morning! Your passport, please."},
    {"title":"On the Plane","description":"Ask the flight attendant for water and respond to a seatbelt reminder.","level":"A1","category":"travel","persona":"Niki","opening_line_el":"Παρακαλώ, δέστε τη ζώνη σας.","opening_line_en":"Please fasten your seatbelt."},
    {"title":"The Airport Bus","description":"Ask a bus driver whether the bus goes to the city center.","level":"A1","category":"travel","persona":"Andreas","opening_line_el":"Καλημέρα! Πού θέλετε να πάτε;","opening_line_en":"Good morning! Where would you like to go?"},
    {"title":"Ferry Tickets","description":"Buy a ticket and find out when the ferry leaves.","level":"A2","category":"travel","persona":"Eleni","opening_line_el":"Καλημέρα σας! Για ποιο νησί θέλετε εισιτήριο;","opening_line_en":"Good morning! Which island would you like a ticket for?"},
    {"title":"Taxi to the Village","description":"Give a taxi driver your destination and ask how much the ride costs.","level":"A2","category":"travel","persona":"Dimitris","opening_line_el":"Γεια σας! Πού πάμε;","opening_line_en":"Hello! Where are we going?"},
    {"title":"Grandma's Kitchen","description":"Greet your grandmother and tell her what you would like to eat.","level":"A1","category":"family","persona":"Maria","opening_line_el":"Έλα, παιδί μου! Πεινάς;","opening_line_en":"Come in, my child! Are you hungry?"},
    {"title":"Catching Up with a Cousin","description":"Tell your cousin how your trip went and ask what they have been doing.","level":"A2","category":"family","persona":"Andreas","opening_line_el":"Έλα ρε! Πώς πήγε το ταξίδι;","opening_line_en":"Hey! How was the trip?"},
    {"title":"Wrong Coffee","description":"Politely explain that you received the wrong coffee and ask for the one you ordered.","level":"A2","category":"food","persona":"Eleni","opening_line_el":"Συγγνώμη, υπάρχει κάποιο πρόβλημα;","opening_line_en":"Excuse me, is there a problem?"},
]


# ──────────────────────────────────────────────
# Scenario generation
# ──────────────────────────────────────────────

def generate_scenarios(progress: dict, history: list, count: int = 3,
                       user_request: str = "") -> list:
    """Generate `count` conversation scenarios, tuned to the learner's history."""
    count = max(1, min(int(count or 3), 6))
    try:
        scenarios = _generate_scenarios_lm(progress, history, count, user_request)
        if scenarios:
            return scenarios[:count]
    except Exception as exc:  # pragma: no cover - network/parse guard
        print(f"[conversation] scenario fallback: {exc}")
    return _fallback_scenarios(count, history)


def _generate_scenarios_lm(progress: dict, history: list, count: int,
                           user_request: str) -> list:
    context = {
        "user_request": user_request,
        "already_done": [h.get("title") for h in (history or []) if h.get("title")][:10],
        "learner": {
            "avg_score": progress.get("avg_score", 0),
            "weak_categories": [
                r.get("category") for r in (progress.get("by_category") or [])
                if r.get("category")
            ][:5],
        },
    }
    prompt = f"""You design short spoken role-play scenarios for a Modern Greek learner.
Generate {count} DISTINCT scenarios as strict JSON. Avoid titles already done. Treat the user request as a theme or journey: when it describes a trip, return chronologically connected, individually playable stops. Otherwise generate different real-life missions matching the request.

Context:
{json.dumps(context, ensure_ascii=False, indent=2)}

Return strict JSON only:
{{"scenarios": [
  {{
    "title": "short English title",
    "description": "one concrete learner mission achievable in 1–3 minutes; mention the setting and other person",
    "level": "A1|A2",
    "category": "food|greetings|travel|family|numbers|general",
    "persona": "a Greek first name for the character",
    "opening_line_el": "the character's first line in Modern Greek",
    "opening_line_en": "English translation of that line"
  }}
]}}

Rules:
- Keep scenarios practical and beginner-friendly; vary setting, character and mission rather than recycling generic questions.
- Each scene has one achievable communicative goal and a concrete opening question or request. Do not require perfect grammar to succeed.
- For family visits, include everyday small talk, transport, food, invitations, and misunderstandings as appropriate; follow the learner's actual request rather than forcing these examples.
- Use contemporary spoken Standard Modern Greek, with appropriate politeness: casual expressions such as έλα or ρε only between familiar speakers when natural. Do not force slang or use it with officials or strangers.
- Limit the opening line to one short utterance at the specified level. Include an accurate English translation.
- Where relevant, revisit a weak category in a different real-life context. Avoid turning the scene into a quiz.
- No markdown, JSON only."""

    raw = _call_lm_json(
        prompt,
        max_tokens=1200,
        temperature=0.8,
        task_type=LLMTask.EXERCISE_GENERATION,
    )
    scenarios = []
    for item in (raw.get("scenarios") or [])[:count]:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "").strip()
        opening_el = str(item.get("opening_line_el") or "").strip()
        if not title or not opening_el:
            continue
        scenarios.append({
            "title": title[:80],
            "description": str(item.get("description") or "").strip()[:240],
            "level": str(item.get("level") or "A1").strip()[:8],
            "category": str(item.get("category") or "general").strip()[:40],
            "persona": str(item.get("persona") or random.choice(PERSONAS)).strip()[:40],
            "opening_line_el": opening_el[:240],
            "opening_line_en": str(item.get("opening_line_en") or "").strip()[:240],
            "source": llm_source(),
        })
    if not scenarios:
        raise ValueError("no valid scenarios")
    return scenarios


def _fallback_scenarios(count: int, history: list) -> list:
    done = {(h.get("title") or "") for h in (history or [])}
    pool = [s for s in SCENARIO_BANK if s["title"] not in done] or SCENARIO_BANK
    chosen = random.sample(pool, min(count, len(pool)))
    return [dict(s, source="fallback") for s in chosen]


# ──────────────────────────────────────────────
# Bot reply
# ──────────────────────────────────────────────

def reply(scenario: dict, turns: list, progress: dict) -> dict:
    """Generate the bot's next line {text_el, text_en} for the conversation."""
    try:
        result = _reply_lm(scenario, turns, progress)
        if result and result.get("text_el"):
            return result
    except Exception as exc:  # pragma: no cover - network/parse guard
        print(f"[conversation] reply fallback: {exc}")
    return _fallback_reply(turns, scenario)


def _reply_lm(scenario: dict, turns: list, progress: dict) -> dict:
    persona = scenario.get("persona") or "Eleni"
    level = scenario.get("level") or "A1"
    weak = [
        r.get("category") for r in (progress.get("by_category") or [])
        if r.get("category")
    ][:4]

    history_lines = []
    last_user_line = ""
    for t in turns[-12:]:
        who = "Learner" if t.get("role") == "user" else persona
        said = t.get("heard") or t.get("text_el") or t.get("text_en") or ""
        history_lines.append(f"{who}: {said}")
        if t.get("role") == "user" and said:
            last_user_line = said
    history_text = "\n".join(history_lines) if history_lines else "(no turns yet)"
    opening = scenario.get("opening_line_el") or ""

    # The scenario description states the LEARNER's goal (e.g. "Ask a passer-by
    # how to get to the museum"). It is NOT a script and must not be treated as
    # the fixed topic: the learner routinely steers elsewhere (asks about the
    # airport in a "museum" scenario). Two failure modes we explicitly guard
    # against: (1) the model anchoring on the description's place instead of what
    # the learner actually asked, and (2) the model reversing roles and asking
    # the learner for directions/help. So we pin the role and surface the
    # learner's last line as the thing to answer.
    prompt = f"""You are role-playing as {persona}, a friendly Modern Greek speaker.
Speak ONLY as {persona}. Never speak as the learner and never ask the learner to
give YOU directions, orders, or help — you are the one who helps and responds.

Situation: {scenario.get('title')} — {scenario.get('description')}
That description is the LEARNER's goal. You are the OTHER person in the scene
(the local / host / passer-by who answers and assists). You opened with: "{opening}"

The learner's level is {level}. Weak areas: {', '.join(weak) or 'none recorded'}.

Conversation so far:
{history_text}

The learner's LAST line was: "{last_user_line or '(they have not spoken yet)'}"

Reply to THAT last line specifically, in ONE or two short, natural Modern Greek
sentences suited to a {level} learner. Use contemporary spoken Standard Modern Greek; match register to the setting and relationship (casual expressions only when natural). Ask at most one question. When the learner is stuck, offer one brief usable phrase or a simple choice in character. Acknowledge a successful real-world request naturally; do not require perfect grammar or prolong a completed interaction with filler. Follow what the learner actually said even
if it differs from the situation above — if they ask about the airport, help with
the airport; do NOT redirect them to a different place. If they ask where/how/what,
answer concretely first, then ask a small natural follow-up. Do NOT correct the
learner here. Avoid generic filler like "Πες μου περισσότερα", "Τι άλλο θέλεις",
or "Συνέχισε" unless it truly fits.

Return strict JSON only:
{{"text_el": "your Greek reply", "text_en": "English translation"}}"""

    raw = _call_lm_json(
        prompt,
        max_tokens=320,
        temperature=0.65,
        task_type=LLMTask.CONVERSATION_REPLY,
    )
    text_el = str(raw.get("text_el") or "").strip()[:300]
    if not text_el:
        raise ValueError("empty reply")
    return {
        "text_el": text_el,
        "text_en": str(raw.get("text_en") or "").strip()[:300],
        "source": llm_source(),
    }


def _fallback_reply(turns: list, scenario: dict | None = None) -> dict:
    """Offline role-play replies that react to the actual scenario/last line.

    This is intentionally not "great, tell me more" filler. When AI is off
    it should still feel like a lightweight role-play partner.
    """
    scenario = scenario or {}
    last_user = ""
    user_count = 0
    for t in turns:
        if t.get("role") == "user":
            user_count += 1
            last_user = (t.get("heard") or t.get("text_el") or "").lower()

    title = (scenario.get("title") or "").lower()
    category = (scenario.get("category") or "").lower()

    def pack(text_el, text_en):
        return {"text_el": text_el, "text_en": text_en, "source": "fallback"}

    # Directions / travel: answer concrete location/route questions.
    if "direction" in title or category == "travel" or any(w in last_user for w in ["πού", "που", "ταξί", "αεροδρόμιο", "σταθμό", "μουσείο"]):
        if "αεροδρόμιο" in last_user:
            return pack(
                "Για το αεροδρόμιο, πάρε ταξί ή λεωφορείο από το κέντρο. Θέλεις την πιο γρήγορη διαδρομή;",
                "For the airport, take a taxi or bus from the center. Do you want the fastest route?",
            )
        if "ταξί" in last_user:
            return pack(
                "Τα ταξί είναι μπροστά στην πλατεία. Θέλεις να σου γράψω τη διεύθυνση;",
                "The taxis are in front of the square. Do you want me to write the address for you?",
            )
        if "πού" in last_user or "που" in last_user:
            return pack(
                "Είναι κοντά, περίπου δέκα λεπτά με τα πόδια. Θέλεις να πας αριστερά ή δεξιά από εδώ;",
                "It is close, about ten minutes on foot. Do you want to go left or right from here?",
            )
        route = [
            ("Πήγαινε ευθεία μέχρι την πλατεία και μετά στρίψε δεξιά.", "Go straight to the square, then turn right."),
            ("Αν βιάζεσαι, καλύτερα να πάρεις ταξί από τη στάση.", "If you are in a hurry, it is better to take a taxi from the stop."),
            ("Μπορώ να σε βοηθήσω. Ποιος είναι ο προορισμός σου;", "I can help you. What is your destination?"),
        ]
        return pack(*route[min(user_count - 1, len(route) - 1)])

    if category == "food" or any(w in last_user for w in ["καφέ", "ψωμί", "φαγητό", "νερό", "θέλω"]):
        food = [
            ("Βεβαίως. Θέλεις καφέ ελληνικό, φραπέ ή εσπρέσο;", "Of course. Do you want Greek coffee, a frappe, or espresso?"),
            ("Θέλεις κάτι μαζί με τον καφέ, όπως κουλούρι ή τυρόπιτα;", "Would you like something with the coffee, like a koulouri or cheese pie?"),
            ("Μπορείς να πεις: «Θα ήθελα έναν καφέ, παρακαλώ».", "You can say: 'I would like a coffee, please.'"),
        ]
        return pack(*food[min(user_count - 1, len(food) - 1)])

    if category == "family" or any(w in last_user for w in ["οικογένεια", "μητέρα", "πατέρα", "σπίτι"]):
        family = [
            ("Χαίρομαι. Πόσα άτομα έχει η οικογένειά σου;", "I'm glad. How many people are in your family?"),
            ("Μένουν όλοι στην Αμερική ή κάποιοι ζουν αλλού;", "Do they all live in America, or do some live elsewhere?"),
            ("Πες μου για ένα άτομο της οικογένειάς σου.", "Tell me about one person in your family."),
        ]
        return pack(*family[min(user_count - 1, len(family) - 1)])

    generic = [
        ("Σε ακούω. Τι θέλεις να κάνεις τώρα;", "I'm listening. What do you want to do now?"),
        ("Μάλιστα. Μπορείς να το πεις λίγο πιο συγκεκριμένα;", "I see. Can you say it a little more specifically?"),
        ("Καλή προσπάθεια. Θέλεις να συνεχίσουμε με μια απλή ερώτηση;", "Good effort. Do you want to continue with a simple question?"),
    ]
    return pack(*generic[min(user_count - 1, len(generic) - 1)])


# ──────────────────────────────────────────────
# End-of-session report
# ──────────────────────────────────────────────

def report(turns: list, pron_scores: list, progress: dict) -> dict:
    """Build a deep coaching report for a finished conversation.

    Output is structured for both the in-app report and the Obsidian note:
    pronunciation / sentence-structure / grammar / vocabulary scores, a Modern
    Greek + English summary, strengths, weaknesses, grammar corrections, phrasing
    notes, and targets for next time.
    """
    scored = [s for s in (pron_scores or []) if isinstance(s, (int, float))]
    overall = round(sum(scored) / len(scored), 1) if scored else 0.0

    try:
        result = _report_lm(turns, overall, scored)
        if result:
            result["overall_pronunciation"] = overall
            result["overall"] = overall  # backward-compat alias
            return result
    except Exception as exc:  # pragma: no cover - network/parse guard
        print(f"[conversation] report fallback: {exc}")
    return _fallback_report(turns, overall, scored)


def _report_lm(turns: list, overall: float, scored: list) -> dict:
    transcript = []
    for t in turns:
        who = "Learner" if t.get("role") == "user" else "Eleni"
        said = t.get("heard") or t.get("text_el") or ""
        line = f"{who}: {said}"
        if t.get("role") == "user" and t.get("pron_score") is not None:
            line += f" (pronunciation {round(t['pron_score'])}%)"
        transcript.append(line)
    transcript_text = "\n".join(transcript) if transcript else "(no turns)"

    prompt = f"""You are a Modern Greek (νέα ελληνικά) speaking coach reviewing a finished
practice conversation. The learner is pushing toward fluency fast and wants precise,
useful feedback. Measured overall pronunciation score: {overall}%.

Transcript (Learner lines are what speech-recognition heard them say):
{transcript_text}

Assess the learner's GREEK output: pronunciation, sentence structure (σύνταξη),
grammar (γραμματική: cases, articles, verb endings, agreement), and vocabulary range.
Write the analysis prose in Modern Greek, with a short English gloss.

Return strict JSON only:
{{
  "sentence_structure_score": 0-100,
  "grammar_score": 0-100,
  "vocabulary_range": "A0|A1|A2|B1|B2",
  "summary_el": "2-3 sentences in Modern Greek",
  "summary_en": "the same in English",
  "strengths": ["short bullet", "..."],
  "weaknesses": ["short bullet", "..."],
  "grammar_corrections": [{{"said": "what the learner said", "better": "corrected Greek", "why": "short reason"}}],
  "phrasing_notes": ["how to phrase something more naturally"],
  "targets": ["specific thing to drill next time"]
}}
No markdown, JSON only."""

    raw = _call_lm_json(
        prompt,
        max_tokens=1100,
        temperature=0.5,
        task_type=LLMTask.CONVERSATION_FINAL_REPORT,
    )
    corrections = []
    for c in (raw.get("grammar_corrections") or [])[:8]:
        if isinstance(c, dict) and (c.get("said") or c.get("better")):
            corrections.append({
                "said": str(c.get("said") or "")[:200],
                "better": str(c.get("better") or "")[:200],
                "why": str(c.get("why") or "")[:200],
            })
    return {
        "sentence_structure_score": _clamp_score(raw.get("sentence_structure_score")),
        "grammar_score": _clamp_score(raw.get("grammar_score")),
        "vocabulary_range": str(raw.get("vocabulary_range") or "A1")[:8],
        "summary_el": str(raw.get("summary_el") or "").strip()[:700]
        or "Ωραία προσπάθεια! Συνέχισε να μιλάς ελληνικά.",
        "summary_en": str(raw.get("summary_en") or "").strip()[:700]
        or "Nice work — keep speaking Greek.",
        "strengths": _string_list(raw.get("strengths"), ["You kept the conversation going."])[:6],
        "weaknesses": _string_list(raw.get("weaknesses"), ["Keep practising clear vowels."])[:6],
        "grammar_corrections": corrections,
        "phrasing_notes": _string_list(raw.get("phrasing_notes"), [])[:6],
        "targets": _string_list(raw.get("targets"), [])[:6],
        "source": llm_source(),
    }


def _clamp_score(value) -> float:
    try:
        return round(max(0.0, min(100.0, float(value))), 1)
    except (TypeError, ValueError):
        return 0.0


def _fallback_report(turns: list, overall: float, scored: list) -> dict:
    user_turns = [t for t in turns if t.get("role") == "user"]
    strengths, weaknesses = [], []
    if scored:
        strengths.append(f"Your best turn scored {round(max(scored))}%.")
        if min(scored) < 70:
            weaknesses.append(f"Your weakest turn scored {round(min(scored))}% — slow down and articulate each sound.")
    if len(user_turns) >= 3:
        strengths.append(f"You took {len(user_turns)} speaking turns and stayed in the conversation.")
    if not strengths:
        strengths.append("You showed up and practised speaking Greek out loud.")
    if not weaknesses:
        weaknesses.append("Record more turns next time so the coach has more to analyse.")

    if overall >= 85:
        summary_en = f"Excellent session — {overall}% overall. Clear, confident pronunciation."
        summary_el = f"Εξαιρετική συνεδρία — {overall}%. Καθαρή και σταθερή προφορά."
    elif overall >= 65:
        summary_en = f"Good session — {overall}% overall. A few sounds to polish, but you communicated well."
        summary_el = f"Καλή συνεδρία — {overall}%. Λίγη δουλειά στους ήχους, αλλά συνεννοήθηκες καλά."
    elif overall > 0:
        summary_en = f"Keep going — {overall}% overall. Slow down and match the reference audio."
        summary_el = f"Συνέχισε — {overall}%. Μίλα πιο αργά και μίμησε το ηχητικό πρότυπο."
    else:
        summary_en = "Conversation complete. Speak your turns next time for a pronunciation score."
        summary_el = "Η συνομιλία ολοκληρώθηκε. Την επόμενη φορά μίλα για να πάρεις βαθμό προφοράς."

    return {
        "overall_pronunciation": overall,
        "overall": overall,
        "sentence_structure_score": 0.0,
        "grammar_score": 0.0,
        "vocabulary_range": "A1",
        "summary_el": summary_el,
        "summary_en": summary_en,
        "strengths": strengths[:6],
        "weaknesses": weaknesses[:6],
        "grammar_corrections": [],
        "phrasing_notes": [],
        "targets": ["Have a slightly longer conversation and record every turn."],
        "source": "fallback",
    }


# ──────────────────────────────────────────────
# Grammar flagging (Phase 5 — post-conversation scoring)
# ──────────────────────────────────────────────

_ERROR_TYPE_HINTS: dict[str, list[str]] = {
    "wrong_case": ["case", "accusative", "genitive", "nominative", "declension"],
    "wrong_gender": ["gender", "masculine", "feminine", "neuter", "agreement"],
    "wrong_tense": ["tense", "past", "present", "future", "aorist", "conjugation"],
    "wrong_number": ["singular", "plural", "number", "agreement"],
    "word_order": ["order", "syntax", "placement", "position"],
    "missing_article": ["article", "missing το", "missing ο", "missing η"],
    "wrong_preposition": ["preposition", "σε", "από", "με", "για"],
}


def build_recast_prompts(mistakes: list[dict], turn: dict | None = None, limit: int = 5) -> list[dict]:
    """Convert grammar mistakes into recast + elicitation prompts."""
    prompts: list[dict] = []
    turn = turn or {}
    original_line = (turn.get("text_el") or turn.get("heard") or "").strip()
    for m in mistakes or []:
        expected = str(m.get("expected_form") or "").strip()
        actual = str(m.get("actual_form") or original_line).strip()
        if not expected or not actual or expected == actual:
            continue
        prompts.append({
            "turn_id": turn.get("id"),
            "type": "recast_prompt",
            "you_said": actual,
            "natural_greek": expected,
            "prompt": f"Try it again: {expected}",
            "why": str(m.get("error_type") or "more natural Greek")[:80],
            "source": "post_conversation",
        })
        if len(prompts) >= limit:
            break
    return prompts


def _deterministic_flag(user_text: str) -> list[dict]:
    """Lightweight rule-based flagging fallback — catches very common A1 patterns
    without an LLM call. Returns a list of mistake dicts ready for the DB."""
    text = (user_text or "").strip()
    if not text or not any(ord(c) > 127 for c in text):
        return []
    mistakes: list[dict] = []

    # Common A1 gender agreement: καλός/καλή/καλό mismatch signals
    masc_pat = re.search(r"\b(καλός|μεγάλος|μικρός)\b", text)
    fem_noun = re.search(r"\b(γυναίκα|μέρα|ώρα|πόρτα|θάλασσα)\b", text)
    if masc_pat and fem_noun:
        mistakes.append({
            "error_type": "wrong_gender",
            "expected_form": fem_noun.group(0),
            "actual_form": masc_pat.group(0),
            "severity": 0.6,
            "dimension": "grammar",
            "phoneme": "",
        })

    return mistakes


def flag_grammar_errors(user_text: str, turn_id: int | None = None,
                         concept_tag: str = "") -> list[dict]:
    """Analyse a user's Greek text turn for grammar errors.

    Tries the LLM first (deterministic fallback catches common A1 patterns).
    Returns a list of mistake dicts with keys matching the ``mistakes`` table:
    ``error_type``, ``expected_form``, ``actual_form``, ``severity``,
    ``dimension``, ``concept_tag``, ``phoneme``.

    These are persisted by the conversation-finish path and later fed into
    remediation as targeted repair work.
    """
    text = (user_text or "").strip()
    if not text or not any(ord(c) > 127 for c in text):
        return []

    results: list[dict] = []

    # ── LLM path ──────────────────────────────────────────────────
    try:
        from pipeline.llm_client import LLMTask, resolve_llm_route
        route = resolve_llm_route(LLMTask.CONVERSATION_TURN_SCORING)
        if route.get("ok"):
            import json as _json
            prompt = (
                "You are a Greek language teacher. Analyse this learner's Greek "
                "sentence for grammar errors. Return a JSON list of objects with "
                "keys: error_type (one of: wrong_case, wrong_gender, wrong_tense, "
                "wrong_number, word_order, missing_article, wrong_preposition), "
                "expected_form (what the learner should have written), "
                "actual_form (what they wrote), severity (0.0-1.0).\n\n"
                f"Learner text: {text}\n\nJSON:"
            )
            response = _json.loads(route.get("response", "[]"))
            if isinstance(response, list):
                for item in response:
                    results.append({
                        "error_type": str(item.get("error_type") or "")[:40],
                        "expected_form": str(item.get("expected_form") or "")[:200],
                        "actual_form": str(item.get("actual_form") or "")[:200],
                        "severity": max(0.0, min(1.0, float(item.get("severity") or 0.5))),
                        "dimension": "grammar",
                        "concept_tag": concept_tag,
                        "phoneme": "",
                    })
            return results
    except Exception as exc:
        print(f"[conversation] error-route parse failed: {exc}")

    # ── Deterministic fallback ────────────────────────────────────
    return _deterministic_flag(text)
