"""
Media studio — turn a pasted Greek song's lyrics or an EasyGreek-style video
transcript into a staged, level-tagged lesson plan.

Flow:
  raw paste -> analyze (LLM, with a deterministic fallback) -> structured
  analysis (vocab/phrases/lines/grammar, plus questions+response prompts for
  videos) -> an ordered list of lessons the learner unlocks one at a time.

Every generator degrades to a local, rule-based result when the LLM provider is
unavailable, so the feature always produces a usable plan.
"""
import hashlib
import json
import re
import unicodedata
from pathlib import Path

from pipeline import exercise_types, lesson_shapes
from pipeline.curated_lessons import curated_node_exercises
from pipeline.llm_client import LLMTask, llm_source
from pipeline.practice_generator import _call_lm_json


# ── Transcript / lyric cleaning ─────────────────────────────────────────────

# EasyGreek YouTube transcripts arrive with timecodes glued onto words, e.g.
# "...για την0:088 secondsελλάδα..." or "1:101 minute, 10 seconds". Strip them.
_TIMECODE_RE = re.compile(
    r"\d{1,2}:\d{2,}\s*\d*\s*(?:minutes?|seconds?)(?:,\s*\d+\s*seconds?)?",
    re.IGNORECASE,
)
_BRACKET_RE = re.compile(r"\[[^\]]*\]")  # [μουσική], [music], [applause]


def clean_transcript(text: str) -> str:
    """Remove YouTube timecodes and bracketed stage directions, collapse space."""
    text = _BRACKET_RE.sub(" ", text or "")
    text = _TIMECODE_RE.sub(" ", text)
    # Any leftover bare "mm:ss" markers.
    text = re.sub(r"\b\d{1,2}:\d{2}\b", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


_GREEK_RE = re.compile(r"[Ͱ-Ͽἀ-῿]")


def _has_greek(text: str) -> bool:
    return bool(_GREEK_RE.search(text or ""))


# Common Greek function words we don't want to drill as "new vocabulary".
_STOPWORDS = {
    "και", "να", "το", "τη", "την", "της", "του", "τον", "τα", "οι", "ο", "η",
    "ότι", "που", "πιο", "για", "με", "σε", "στο", "στη", "στην", "στον", "στα",
    "δεν", "δε", "μη", "μην", "είναι", "ειναι", "ναι", "όχι", "οχι", "αλλά",
    "αλλα", "ως", "από", "απο", "ένα", "ενα", "μία", "μια", "ένας", "ενας",
    "αυτό", "αυτο", "αυτή", "αυτη", "αυτός", "αυτος", "εγώ", "εγω", "εσύ",
    "εσυ", "μου", "σου", "πως", "πώς", "θα", "ή", "κι", "γι", "στ", "τι",
}

# ponytail: hash of this module's source — media exercise cache auto-invalidates
# when the builders change, instead of a hand-bumped int. Same bug-class fix as
# CURATED_EXERCISE_VERSION / _UNIT1_EXERCISE_VERSION.
try:
    MEDIA_EXERCISE_VERSION = "h" + hashlib.sha1(Path(__file__).read_bytes()).hexdigest()[:11]
except OSError:
    MEDIA_EXERCISE_VERSION = "h-media-static"

_MEANING_PLACEHOLDERS = {
    "", "...", "-", "—", "n/a", "na", "none", "unknown",
    "meaning generated from context", "generated from context",
}

_COMMON_MEDIA_GLOSSES = {
    "αδιαφορο": "indifferent; not important",
    "αγαπω": "I love",
    "αγαπη": "love",
    "ακουω": "I hear; I listen",
    "αλλη": "other; another",
    "αλλο": "other; another",
    "αλλα": "other things",
    "αμα": "if; when",
    "ανθρωπος": "person; human",
    "απαντηση": "answer",
    "βλεπω": "I see; I watch",
    "γνωμη": "opinion",
    "δρομος": "road; street",
    "εδω": "here",
    "εκει": "there",
    "ελλαδα": "Greece",
    "ελληνας": "Greek man; Greek person",
    "ελληνες": "Greeks",
    "ελληνιδα": "Greek woman",
    "ελληνιδες": "Greek women",
    "ζωη": "life",
    "θελω": "I want",
    "θαλασσα": "sea",
    "ηλιος": "sun",
    "ιστορια": "history; story",
    "καρδια": "heart",
    "κοσμος": "world; people",
    "λαμπρο": "bright; shining",
    "λαος": "people; nation",
    "λεω": "I say",
    "λιγο": "a little",
    "μερα": "day",
    "μονο": "only; alone",
    "νυχτα": "night",
    "ομορφος": "beautiful",
    "παντα": "always",
    "παω": "I go",
    "περηφανη": "proud (feminine)",
    "περηφανες": "proud (feminine plural)",
    "περηφανοι": "proud (masculine plural)",
    "περηφανος": "proud",
    "περπατω": "I walk",
    "πραγμα": "thing",
    "πραγματα": "things",
    "προβλημα": "problem",
    "σημερα": "today",
    "σκεφτομαι": "I think",
    "σπιτι": "house; home",
    "συμβαινουν": "they happen; they are happening",
    "συμφωνω": "I agree",
    "τελος": "end; finally",
    "τωρα": "now",
    "φεγγαρι": "moon",
    "φεγγε": "shine!; give light!",
    "φιλος": "friend (male)",
    "φιλη": "friend (female)",
    "φωνη": "voice",
    "χωρα": "country",
    "χρονος": "time; year",
}

_FALLBACK_EN_DISTRACTORS = [
    "house", "water", "today", "person", "city", "question", "answer",
    "food", "friend", "street", "time", "place",
]

_FALLBACK_EL_DISTRACTORS = [
    "σπίτι", "νερό", "σήμερα", "άνθρωπος", "πόλη", "ερώτηση",
    "απάντηση", "φαγητό", "φίλος", "δρόμος", "χρόνος", "μέρος",
]


def _normalize(word: str) -> str:
    word = unicodedata.normalize("NFD", (word or "").lower())
    word = "".join(c for c in word if unicodedata.category(c) != "Mn")
    return "".join(c for c in word if c.isalpha())


def _clean_meaning(value: str) -> str:
    text = str(value or "").strip()
    if text.lower() in _MEANING_PLACEHOLDERS:
        return ""
    return text


def _meaning_for(greek: str, *candidates: str, lookup: dict | None = None) -> str:
    greek_key = _normalize(greek)
    for candidate in candidates:
        meaning = _clean_meaning(candidate)
        if not meaning:
            continue
        if _normalize(meaning) == greek_key:
            continue
        if _has_greek(meaning) and not re.search(r"[A-Za-z]", meaning):
            continue
        return meaning
    return (lookup or {}).get(greek_key) or _COMMON_MEDIA_GLOSSES.get(greek_key, "")


def _level_for(word: str) -> str:
    """Cheap heuristic CEFR flag when the LLM isn't available."""
    base = _normalize(word)
    if len(base) <= 4:
        return "A1"
    if len(base) <= 7:
        return "A2"
    if len(base) <= 10:
        return "B1"
    return "B2"


def _vocab_lookup(curriculum: dict) -> dict:
    """Build greek(normalized) -> english from the local curriculum vocabulary."""
    lookup = {}
    for entry in (curriculum or {}).get("alphabet", []) or []:
        greek = entry.get("example_word") or ""
        english = entry.get("example_meaning") or ""
        if greek and english:
            lookup[_normalize(greek)] = english
    for items in (curriculum or {}).get("vocabulary", {}).values():
        for entry in items or []:
            greek = entry.get("greek") or entry.get("word") or ""
            english = (
                entry.get("english") or entry.get("english_meaning")
                or entry.get("meaning") or entry.get("definition")
                or entry.get("translation") or entry.get("gloss") or ""
            )
            if greek and english:
                lookup[_normalize(greek)] = english
    return lookup


def _chunks(seq, size):
    for i in range(0, len(seq), size):
        yield seq[i:i + size]


# ── Deterministic fallback analysis ─────────────────────────────────────────

def _fallback_analysis(kind: str, title: str, text: str, curriculum: dict) -> dict:
    cleaned = clean_transcript(text)
    lookup = _vocab_lookup(curriculum)

    # Lines: real newlines for songs; sentence-ish splits for video prose.
    if kind == "song":
        raw_lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    else:
        raw_lines = [s.strip() for s in re.split(r"(?<=[.;!?·])\s+|\n+", cleaned) if s.strip()]
    lines = [{"greek": ln, "english": ""} for ln in raw_lines if _has_greek(ln)][:60]

    # Vocab: dedupe content words, prefer ones we can translate locally.
    seen, vocab = set(), []
    for token in re.findall(r"[Ͱ-Ͽἀ-῿]+", cleaned):
        norm = _normalize(token)
        if not norm or norm in seen or norm in _STOPWORDS or len(norm) < 3:
            continue
        english = _meaning_for(token, lookup=lookup)
        if not english:
            continue
        seen.add(norm)
        vocab.append({
            "greek": token,
            "english": english,
            "ipa": "",
            "pos": "",
            "level": _level_for(token),
            "note": "",
        })
    # Words we can gloss first, then the rest; cap so plans stay digestible.
    vocab.sort(key=lambda v: (v["english"] == "", v["level"]))
    vocab = vocab[:36]

    analysis = {
        "title": title or ("Untitled song" if kind == "song" else "Untitled video"),
        "kind": kind,
        "summary_en": "Local analysis (AI provider was unavailable). Vocabulary was "
                      "extracted from your pasted text and matched against the app's "
                      "curriculum where possible.",
        "overall_level": _dominant_level(vocab),
        "sections": [{"label": "Full text", "lines": lines}],
        "vocab": vocab,
        "phrases": [],
        "grammar_notes": [],
    }
    if kind == "video":
        analysis["questions"] = _extract_questions(raw_lines)
        analysis["response_prompts"] = _fallback_response_prompts(title)
    return analysis


def _dominant_level(vocab: list) -> str:
    if not vocab:
        return "A1"
    counts = {}
    for v in vocab:
        counts[v.get("level", "A1")] = counts.get(v.get("level", "A1"), 0) + 1
    return max(counts, key=counts.get)


def _extract_questions(lines: list) -> list:
    """Pull interviewer-style questions out of a transcript (lines with '?')."""
    questions = []
    for ln in lines:
        if "?" in ln or "πώς" in ln.lower() or "γιατί" in ln.lower():
            clause = ln.split("?")[0].strip()
            if _has_greek(clause) and 2 <= len(clause.split()) <= 18:
                questions.append({"greek": clause + ";", "english": "", "level": "A2"})
        if len(questions) >= 8:
            break
    if not questions:
        questions = [
            {"greek": "Τι σκέφτεσαι γι' αυτό το θέμα;",
             "english": "What do you think about this topic?", "level": "A2"},
        ]
    return questions


def _fallback_response_prompts(title: str) -> list:
    return [
        {"prompt_en": "Give your own answer to the interviewer's main question, in Greek.",
         "greek_starter": "Νομίζω ότι..."},
        {"prompt_en": "Say whether you agree with the people in the video and why.",
         "greek_starter": "Συμφωνώ / Δεν συμφωνώ γιατί..."},
    ]


# ── LLM analysis ────────────────────────────────────────────────────────────

def _analysis_prompt(kind: str, title: str, cleaned: str) -> str:
    extra = ""
    if kind == "video":
        extra = (
            '  "questions": [{"greek":"a question the speakers ask people","english":"...","level":"A1|A2|B1"}],\n'
            '  "response_prompts": [{"prompt_en":"speak about ... (what the learner should talk about)","greek_starter":"a natural Greek sentence opener"}],\n'
        )
    return f"""You are a Modern Greek teacher. Analyze the {kind} below for a learner.
Return STRICT JSON only (no markdown). Translate naturally into English.
Flag the CEFR level (A1, A2, B1, B2) of each vocabulary item and phrase.

{kind.title()} title: {title or "(none given)"}
Text:
\"\"\"
{cleaned[:6000]}
\"\"\"

Required schema:
{{
  "title": "{title or 'a short descriptive title'}",
  "summary_en": "2-3 sentence summary of what it is about",
  "overall_level": "A1|A2|B1|B2",
  "sections": [{{"label":"Verse 1 / part","lines":[{{"greek":"original line","english":"translation"}}]}}],
  "vocab": [{{"greek":"word","english":"meaning","ipa":"","pos":"noun|verb|adj|...","level":"A1|A2|B1|B2","note":"usage note"}}],
  "phrases": [{{"greek":"useful phrase","english":"meaning","level":"A1|A2|B1|B2","note":"when to use it"}}],
  "grammar_notes": [{{"point":"grammar feature seen here","explanation":"short learner-friendly explanation"}}],
{extra}}}
Keep vocab to the 30 most useful words. Use the real lines from the text."""


def _validate_analysis(kind: str, raw: dict, title: str) -> dict:
    if not isinstance(raw, dict):
        raise ValueError("analysis must be an object")

    def _items(key, fields):
        out = []
        for it in (raw.get(key) or []):
            if not isinstance(it, dict):
                continue
            out.append({f: str(it.get(f) or "") for f in fields})
        return out

    sections = []
    for sec in (raw.get("sections") or []):
        if not isinstance(sec, dict):
            continue
        lines = [
            {"greek": str(l.get("greek") or ""), "english": str(l.get("english") or "")}
            for l in (sec.get("lines") or []) if isinstance(l, dict) and l.get("greek")
        ]
        if lines:
            sections.append({"label": str(sec.get("label") or "Part"), "lines": lines})

    analysis = {
        "title": str(raw.get("title") or title or "Untitled")[:160],
        "kind": kind,
        "summary_en": str(raw.get("summary_en") or "")[:600],
        "overall_level": str(raw.get("overall_level") or "A1")[:4],
        "sections": sections[:12],
        "vocab": _items("vocab", ["greek", "english", "ipa", "pos", "level", "note"])[:40],
        "phrases": _items("phrases", ["greek", "english", "level", "note"])[:20],
        "grammar_notes": _items("grammar_notes", ["point", "explanation"])[:10],
    }
    if kind == "video":
        analysis["questions"] = _items("questions", ["greek", "english", "level"])[:10]
        analysis["response_prompts"] = _items("response_prompts", ["prompt_en", "greek_starter"])[:6]
        if not analysis["questions"]:
            analysis["questions"] = _extract_questions(
                [l["greek"] for s in sections for l in s["lines"]]
            )
        if not analysis["response_prompts"]:
            analysis["response_prompts"] = _fallback_response_prompts(title)
    return analysis


def _backfill_analysis_meanings(analysis: dict, curriculum: dict) -> dict:
    """Keep generated media vocab teachable: no blank/placeholder meanings."""
    lookup = _vocab_lookup(curriculum)
    for key in ("vocab", "phrases"):
        filled = []
        for item in analysis.get(key, []) or []:
            if not isinstance(item, dict):
                continue
            greek = str(item.get("greek") or "").strip()
            if not greek:
                continue
            english = _meaning_for(
                greek,
                item.get("english"),
                item.get("meaning"),
                item.get("definition"),
                item.get("translation"),
                item.get("gloss"),
                lookup=lookup,
            )
            if not english:
                continue
            next_item = dict(item)
            next_item["english"] = english
            next_item["level"] = next_item.get("level") or _level_for(greek)
            filled.append(next_item)
        analysis[key] = filled
    return analysis


def analyze_media(kind: str, title: str, text: str, curriculum: dict) -> dict:
    """Analyze a pasted song/video. Returns (analysis, source)."""
    kind = "song" if kind == "song" else "video"
    cleaned = clean_transcript(text)
    if not _has_greek(cleaned):
        raise ValueError("No Greek text found in the pasted content.")

    try:
        raw = _call_lm_json(
            _analysis_prompt(kind, title, cleaned),
            max_tokens=2600,
            temperature=0.4,
            task_type=LLMTask.SONG_ANALYSIS,
        )
        analysis = _validate_analysis(kind, raw, title)
        analysis = _backfill_analysis_meanings(analysis, curriculum)
        if not analysis["vocab"]:
            raise ValueError("LLM returned no vocabulary")
        analysis["source"] = llm_source()
        return analysis
    except Exception as exc:
        print(f"[media] analysis fallback: {exc}")
        analysis = _fallback_analysis(kind, title, text, curriculum)
        analysis = _backfill_analysis_meanings(analysis, curriculum)
        analysis["source"] = "fallback"
        return analysis


# ── Lesson plan construction ────────────────────────────────────────────────

def build_lesson_plan(analysis: dict) -> list:
    """Turn an analysis into an ordered, gated list of lessons.

    Order is pedagogical: learn the words/phrases first, then comprehension,
    then (for videos) practice answering the interviewer's questions and
    speaking your own opinion — i.e. you only reach the speaking challenges
    after working through the vocabulary, matching the requested flow.
    """
    kind = analysis.get("kind", "song")
    vocab = analysis.get("vocab", [])
    phrases = analysis.get("phrases", [])
    lines = [l for s in analysis.get("sections", []) for l in s.get("lines", [])]
    lessons = []

    for i, chunk in enumerate(_chunks(vocab, 6)):
        lessons.append({
            "kind": "vocab",
            "title": f"New words — set {i + 1}",
            "payload": {
                "instructions": "Listen, learn the meaning, and say each word aloud.",
                "items": chunk,
            },
        })

    for i, chunk in enumerate(_chunks(phrases, 5)):
        lessons.append({
            "kind": "phrases",
            "title": f"Key phrases — set {i + 1}",
            "payload": {
                "instructions": "Practice these phrases the way they are really used.",
                "items": chunk,
            },
        })

    if lines:
        lessons.append({
            "kind": "comprehension",
            "title": "Understand the lines",
            "payload": {
                "instructions": "Read each line and check you understand the meaning.",
                "items": lines[:24],
            },
        })

    if kind == "song":
        if lines:
            lessons.append({
                "kind": "speaking",
                "title": "Sing / read it back",
                "payload": {
                    "instructions": "Read each line aloud and match the pronunciation. "
                                    "Record yourself to get a score.",
                    "items": lines[:16],
                },
            })
    else:
        questions = analysis.get("questions", [])
        if questions:
            lessons.append({
                "kind": "speaking",
                "title": "Answer their questions",
                "payload": {
                    "instructions": "These are the questions the interviewer asks. "
                                    "Answer each one aloud in Greek.",
                    "items": questions,
                },
            })
        prompts = analysis.get("response_prompts", [])
        if prompts:
            lessons.append({
                "kind": "response",
                "title": "Speak your opinion",
                "payload": {
                    "instructions": "Now give your own response on the topic, like the "
                                    "people in the video. Use the starter if you need it.",
                    "items": prompts,
                },
            })

    if not lessons:  # extremely short paste — at least give one review lesson
        lessons.append({
            "kind": "comprehension",
            "title": "Review",
            "payload": {"instructions": "Review the text.", "items": lines or []},
        })
    return lessons


# Map a media lesson to the curriculum section/skill it should train, so that
# completing it feeds the same CEFR progress engine the dashboard reads.
LESSON_CONCEPT = {
    "vocab": ("vocabulary", "vocabulary"),
    "phrases": ("reading", "reading"),
    "comprehension": ("listening", "listening"),
    "speaking": ("speaking", "speaking"),
    "response": ("speaking", "speaking"),
}


# ── Interactive (Duolingo-style) exercise generation ────────────────────────
#
# Vocab/phrase lessons turn into a sequence of interactive steps that actually
# prove understanding: a learn card, then multiple-choice meaning checks, a
# reverse "pick the Greek" check, a fill-in-the-blank in a real sentence, and a
# listening check. DeepSeek supplies the creative content (example sentences,
# usage notes, the meaning when the fallback analysis left it blank); Python
# assembles the exercise structure and picks distractors so the result is always
# valid even when the LLM is unavailable.

def _enrich_prompt(items: list) -> str:
    compact = [{"greek": it.get("greek", ""), "english": it.get("english", "")} for it in items]
    return f"""You are a Modern Greek teacher building an interactive vocabulary lesson.
For EACH item below, return enriched data as STRICT JSON (no markdown).

Items:
{json.dumps(compact, ensure_ascii=False)}

Return:
{{"words":[{{
  "greek":"the Greek word exactly as given",
  "english":"concise English meaning (fix or fill if missing)",
  "ipa":"rough IPA",
  "pos":"noun|verb|adjective|adverb|phrase|...",
  "example_el":"a short natural Greek sentence USING the word",
  "example_en":"English translation of that sentence",
  "note":"one short usage/memory tip",
  "distractors_en":["3 plausible but WRONG English meanings"],
  "distractors_el":["3 plausible but WRONG Greek words, same part of speech"]
}}]}}
Keep sentences A1-A2 simple. Every word in the list must appear exactly once."""


def _enrich_vocab(items: list, curriculum: dict) -> list:
    """Enrich each vocab item with an example sentence, note, and distractors.

    Tries the LLM, then backfills anything missing deterministically so the
    exercise builder always has what it needs.
    """
    lookup = _vocab_lookup(curriculum)
    enriched_by_key = {}

    try:
        raw = _call_lm_json(
            _enrich_prompt(items),
            max_tokens=2200,
            temperature=0.5,
            task_type=LLMTask.EXERCISE_GENERATION,
        )
        for w in (raw.get("words") or []):
            if isinstance(w, dict) and w.get("greek"):
                enriched_by_key[_normalize(w["greek"])] = w
    except Exception as exc:
        print(f"[media] exercise enrich fallback: {exc}")

    en_pool, el_pool = _distractor_pools(items, curriculum)
    out = []
    for it in items:
        greek = it.get("greek", "")
        key = _normalize(greek)
        ai = enriched_by_key.get(key, {})
        english = _meaning_for(
            greek,
            ai.get("english"),
            it.get("english"),
            it.get("meaning"),
            it.get("definition"),
            it.get("translation"),
            it.get("gloss"),
            lookup=lookup,
        )
        d_en = [d for d in (ai.get("distractors_en") or []) if d and _normalize(d) != _normalize(english)]
        d_el = [d for d in (ai.get("distractors_el") or []) if d and _normalize(d) != key]
        if len(d_en) < 3:
            d_en += _pick_distractors(english, en_pool, 3 - len(d_en), exclude=d_en)
        if len(d_en) < 3:
            d_en += _pick_distractors(english, _FALLBACK_EN_DISTRACTORS, 3 - len(d_en), exclude=d_en)
        if len(d_el) < 3:
            d_el += _pick_distractors(greek, el_pool, 3 - len(d_el), exclude=d_el)
        if len(d_el) < 3:
            d_el += _pick_distractors(greek, _FALLBACK_EL_DISTRACTORS, 3 - len(d_el), exclude=d_el)
        example_el = (ai.get("example_el") or "").strip()
        example_en = (ai.get("example_en") or "").strip()
        if greek and greek not in example_el:
            example_el = f"Η λέξη «{greek}» σημαίνει «{english}»."
            example_en = f"The word \"{greek}\" means \"{english}\"."
        out.append({
            "greek": greek,
            "english": english,
            "ipa": ai.get("ipa") or it.get("ipa") or "",
            "pos": ai.get("pos") or it.get("pos") or "",
            "level": it.get("level") or "A1",
            "example_el": example_el,
            "example_en": example_en,
            "note": (ai.get("note") or it.get("note") or "").strip(),
            "distractors_en": d_en[:3],
            "distractors_el": d_el[:3],
        })
    return out


def _distractor_pools(items: list, curriculum: dict) -> tuple[list, list]:
    en, el = [], []
    for it in items:
        if it.get("english"):
            en.append(it["english"])
        if it.get("greek"):
            el.append(it["greek"])
    for vals in (curriculum or {}).get("vocabulary", {}).values():
        for e in vals or []:
            if e.get("english"):
                en.append(e["english"])
            g = e.get("greek") or e.get("word")
            if g:
                el.append(g)
    return en, el


def _pick_distractors(answer: str, pool: list, n: int, exclude: list | None = None) -> list:
    import random
    seen = {_normalize(answer)} | {_normalize(x) for x in (exclude or [])}
    candidates = [c for c in pool if c and _normalize(c) not in seen]
    random.shuffle(candidates)
    out, used = [], set()
    for c in candidates:
        nc = _normalize(c)
        if nc in used:
            continue
        used.add(nc)
        out.append(c)
        if len(out) >= n:
            break
    return out


def _shuffled(seq: list) -> list:
    import random
    out = list(seq)
    random.shuffle(out)
    return out


def build_exercises(items: list, curriculum: dict) -> list:
    """Build an ordered list of interactive exercise steps from vocab items."""
    import random
    enriched = [w for w in _enrich_vocab(items, curriculum) if w.get("greek") and w.get("english")]
    learn_steps, quiz_steps = [], []

    for w in enriched:
        greek, english = w["greek"], w["english"]
        learn_steps.append({
            "type": "learn",
            "greek": greek,
            "english": english,
            "ipa": w["ipa"],
            "pos": w["pos"],
            "level": w["level"],
            "example_el": w["example_el"],
            "example_en": w["example_en"],
            "note": w["note"],
        })

        bank = []
        bank.append({
            "type": "choose_meaning",
            "greek": greek,
            "english": english,
            "prompt": greek,
            "answer": english,
            "choices": _shuffled([english] + w["distractors_en"]),
        })
        bank.append({
            "type": "choose_word",
            "greek": greek,
            "english": english,
            "prompt": english,
            "answer": greek,
            "choices": _shuffled([greek] + w["distractors_el"]),
            "audio": True,
        })
        if w["example_el"] and greek and greek in w["example_el"]:
            blanked = w["example_el"].replace(greek, "_____", 1)
            bank.append({
                "type": "fill_blank",
                "greek": greek,
                "english": english,
                "prompt": blanked,
                "prompt_en": w["example_en"],
                "answer": greek,
                "choices": _shuffled([greek] + w["distractors_el"]),
            })
        bank.append(_dictation_step(w))
        bank.append(_picture_choice_step(w, enriched))
        bank.append(_listening_comprehension_step([w, *[x for x in enriched if x["greek"] != greek]][:4]))
        if " " in greek:
            bank.append(_dialogue_cloze_step(w, enriched))
        bank.append({
            "type": "recall",
            "greek": greek,
            "english": english,
            "prompt": greek,
            "answer": greek,
        })
        random.shuffle(bank)
        quiz_steps.extend(bank[:5])

    pairs = _match_pairs_step(enriched)
    if pairs:
        quiz_steps.insert(0, pairs)

    random.shuffle(quiz_steps)
    exercises = learn_steps + quiz_steps
    for exercise in exercises:
        exercise["_media_generation_version"] = MEDIA_EXERCISE_VERSION
        exercise_types.attach_metadata(exercise)
    return exercises


def media_exercises_fresh(payload: dict | None) -> bool:
    """True when cached media exercises use current rigorous format."""
    payload = payload or {}
    exercises = payload.get("exercises") or []
    if not exercises:
        return False
    if payload.get("exercise_version") == MEDIA_EXERCISE_VERSION:
        return True
    return any(
        isinstance(ex, dict) and ex.get("_media_generation_version") == MEDIA_EXERCISE_VERSION
        for ex in exercises
    )


# ── Learn Path node lessons ─────────────────────────────────────────────────

def _vocab_for_topic(caption: str, curriculum: dict, n: int = 6) -> list:
    """Pick curriculum vocabulary that best matches a Learn Path node caption."""
    vocab = (curriculum or {}).get("vocabulary", {})
    cap = _normalize(caption)
    cap_words = set(cap.split())

    chosen = None
    for catname, items in vocab.items():
        nc = _normalize(catname)
        if nc and (nc in cap or cap in nc):
            chosen = items
            break
    if chosen is None:
        for catname, items in vocab.items():
            if set(_normalize(catname).split()) & cap_words:
                chosen = items
                break
    if chosen is None:
        chosen = [it for items in vocab.values() for it in (items or [])]

    out = []
    for e in (chosen or [])[: n * 2]:
        greek = e.get("greek") or e.get("word") or ""
        if not greek:
            continue
        out.append({
            "greek": greek,
            "english": e.get("english") or e.get("english_meaning") or "",
            "ipa": e.get("ipa") or "",
            "level": e.get("level") or "A1",
        })
        if len(out) >= n:
            break
    return out


# Node kinds that should include spoken practice ("speak to a person") steps.
_SPEAKING_KINDS = {"pronunciation", "conversation_challenge", "sentence_builder", "lesson", "boss_challenge"}
ONBOARDING_UNIT_ID = "A1-U01"
# ponytail: hash of this module's source — onboarding (A1-U01) cache auto-invalidates
# when the unit-1 builders change. Same bug-class fix as CURATED_EXERCISE_VERSION.
try:
    _UNIT1_EXERCISE_VERSION = "h" + hashlib.sha1(Path(__file__).read_bytes()).hexdigest()[:11]
except OSError:
    _UNIT1_EXERCISE_VERSION = "h-unit1-static"


def is_onboarding_unit(unit_id: str) -> bool:
    return str(unit_id or "") == ONBOARDING_UNIT_ID


def onboarding_pass_condition(unit_id: str, kind: str = "") -> dict:
    """Pass rule exposed to the client for the current lightweight Learn Path.

    Unit 1 spoken items are coached feedback, not progression gates. This mirrors
    the planned-path spec change without requiring the full catalog tables yet.
    """
    if is_onboarding_unit(unit_id):
        return {
            "min_exercises_correct": 8,
            "gop_target": None,
            "includes_spoken": False,
            "coached_spoken": True,
        }
    if kind in _SPEAKING_KINDS:
        return {"min_exercises_correct": 8, "gop_target": 0.80, "includes_spoken": True}
    return {"min_exercises_correct": 8, "gop_target": None, "includes_spoken": False}


def has_onboarding_policy(exercises: list | None) -> bool:
    return any(
        e.get("onboarding_priority") or e.get("coached") or e.get("counts_for_mastery") is False
        for e in (exercises or [])
        if isinstance(e, dict)
    )


def unit1_exercises_fresh(exercises: list | None) -> bool:
    """True if the cached Unit 1 exercises have the current version marker."""
    for e in (exercises or []):
        if isinstance(e, dict) and e.get("_unit1_generation_version") == _UNIT1_EXERCISE_VERSION:
            return True
    return False


def _unit1_items() -> list:
    return [
        {"greek": "\u03b3\u03b5\u03b9\u03b1", "english": "hello", "ipa": "\u029da", "level": "A1"},
        {"greek": "\u03ba\u03b1\u03bb\u03b7\u03bc\u03ad\u03c1\u03b1", "english": "good morning", "ipa": "", "level": "A1"},
        {"greek": "\u03b5\u03c5\u03c7\u03b1\u03c1\u03b9\u03c3\u03c4\u03ce", "english": "thank you", "ipa": "", "level": "A1"},
        {"greek": "\u03bc\u03b5 \u03bb\u03ad\u03bd\u03b5", "english": "my name is", "ipa": "", "level": "A1"},
        {"greek": "\u03b5\u03af\u03bc\u03b1\u03b9", "english": "I am", "ipa": "", "level": "A1"},
        {"greek": "\u03b1\u03c0\u03cc", "english": "from", "ipa": "", "level": "A1"},
    ]


def _unit1_shared_warmup() -> list:
    hello = "\u03b3\u03b5\u03b9\u03b1"
    good_morning = "\u03ba\u03b1\u03bb\u03b7\u03bc\u03ad\u03c1\u03b1"
    return [
        {
            "type": "warmup_recognition",
            "prompt": f"{hello} = hello",
            "answer": "I recognize it",
            "choices": ["I recognize it"],
            "feedback": "First win: you recognized your first Greek greeting.",
            "onboarding_priority": True,
            "onboarding_order": 1,
            "counts_for_mastery": False,
            "_unit1_generation_version": _UNIT1_EXERCISE_VERSION,
        },
        {
            "type": "warmup_recognition",
            "prompt": f"{good_morning} = good morning",
            "answer": "Got it",
            "choices": ["Got it"],
            "feedback": "Good. Recognition comes before production.",
            "onboarding_priority": True,
            "onboarding_order": 2,
            "counts_for_mastery": False,
        },
    ]


def _unit1_coached_speak(it: dict, order: int) -> dict:
    return {
        "type": "speak",
        "greek": it["greek"],
        "english": it["english"],
        "ipa": it.get("ipa", ""),
        "level": it.get("level", "A1"),
        "coached": True,
        "counts_for_mastery": False,
        "feedback_mode": "coached_pronunciation",
        "onboarding_order": order,
    }


def _unit1_sentence_builder_exercises() -> list:
    items = _unit1_items()
    hello = items[0]["greek"]
    my_name = items[3]["greek"]
    i_am = items[4]["greek"]
    from_word = items[5]["greek"]

    exercises = [
        {
            "type": "choose_meaning",
            "greek": my_name, "english": "my name is", "prompt": my_name,
            "answer": "my name is",
            "choices": ["my name is", "I want", "how much", "where is"],
            "onboarding_order": 3,
        },
        {
            "type": "fill_blank",
            "greek": my_name, "english": "my name is",
            "prompt": "_____ \u03bb\u03ad\u03bd\u03b5 \u0386\u03bd\u03bd\u03b1.",
            "prompt_en": "My name is Anna.",
            "answer": "\u039c\u03b5",
            "choices": ["\u039c\u03b5", "\u0395\u03af\u03bc\u03b1\u03b9", "\u0391\u03c0\u03cc", "\u03a4\u03bf"],
            "onboarding_order": 4,
        },
        {
            "type": "choose_meaning",
            "greek": from_word, "english": "from", "prompt": from_word,
            "answer": "from",
            "choices": ["from", "to", "in", "with"],
            "onboarding_order": 5,
        },
        {
            "type": "fill_blank",
            "greek": from_word, "english": "from",
            "prompt": "\u0395\u03af\u03bc\u03b1\u03b9 _____ \u03c4\u03b7\u03bd \u0391\u03bc\u03b5\u03c1\u03b9\u03ba\u03ae.",
            "prompt_en": "I am from America.",
            "answer": from_word,
            "choices": [from_word, hello, i_am, "\u03bc\u03b5"],
            "onboarding_order": 6,
        },
        {
            "type": "choose_word",
            "greek": i_am, "english": "I am", "prompt": "I am",
            "answer": i_am,
            "choices": [i_am, from_word, hello, my_name],
            "audio": True,
            "onboarding_order": 7,
        },
        {
            "type": "fill_blank",
            "greek": i_am, "english": "I am",
            "prompt": "_____ \u03b1\u03c0\u03cc \u03c4\u03b7\u03bd \u0395\u03bb\u03bb\u03ac\u03b4\u03b1.",
            "prompt_en": "I am from Greece.",
            "answer": i_am,
            "choices": [i_am, from_word, hello, my_name],
            "onboarding_order": 8,
        },
    ]
    spoke = [
        {"greek": my_name, "english": "my name is", "ipa": "", "level": "A1"},
        {"greek": f"{i_am} {from_word} \u03c4\u03b7\u03bd \u0395\u03bb\u03bb\u03ac\u03b4\u03b1",
         "english": "I am from Greece", "ipa": "", "level": "A1"},
        {"greek": f"{my_name} \u0386\u03bd\u03bd\u03b1", "english": "My name is Anna",
         "ipa": "", "level": "A1"},
        {"greek": i_am, "english": "I am", "ipa": "", "level": "A1"},
    ]
    for order, it in enumerate(spoke, start=len(exercises) + 1):
        exercises.append(_unit1_coached_speak(it, order))
    return exercises


def _unit1_conversation_challenge_exercises() -> list:
    items = _unit1_items()
    hello = items[0]["greek"]
    my_name = items[3]["greek"]
    i_am = items[4]["greek"]
    from_word = items[5]["greek"]

    exercises = [
        {
            "type": "dialogue_cloze",
            "greek": my_name, "english": "my name is",
            "turns": [
                {"speaker": "\ud83d\udc64", "text": f"{hello}! \u03a0\u03ce\u03c2 \u03c3\u03b5 \u03bb\u03ad\u03bd\u03b5;"},
                {"speaker": "\ud83d\udc64", "text": "_____ \u0386\u03bd\u03bd\u03b1."},
            ],
            "prompt": "Complete the reply",
            "answer": my_name,
            "choices": _shuffled([my_name, "\u0395\u03af\u03bc\u03b1\u03b9", "\u0391\u03c0\u03cc",
                                  "\u039d\u03b1\u03b9"]),
            "onboarding_order": 3,
        },
        {
            "type": "choose_meaning",
            "greek": hello, "english": "hello", "prompt": hello,
            "answer": "hello",
            "choices": ["hello", "goodbye", "please", "sorry"],
            "onboarding_order": 4,
        },
        {
            "type": "choose_meaning",
            "greek": my_name, "english": "my name is", "prompt": my_name,
            "answer": "my name is",
            "choices": ["my name is", "I want", "how much", "where is"],
            "onboarding_order": 5,
        },
        {
            "type": "dialogue_cloze",
            "greek": f"{i_am} {from_word}", "english": "I am from",
            "turns": [
                {"speaker": "\ud83d\udc64", "text": "\u0391\u03c0\u03cc \u03c0\u03bf\u03cd \u03b5\u03af\u03c3\u03b1\u03b9;"},
                {"speaker": "\ud83d\udc64", "text": "_____ \u03c4\u03b7\u03bd \u0391\u03b3\u03b3\u03bb\u03af\u03b1."},
            ],
            "prompt": "Complete the reply",
            "answer": f"{i_am} {from_word}",
            "choices": _shuffled([f"{i_am} {from_word}", hello, "\u03a0\u03ce\u03c2",
                                  "\u039a\u03b1\u03bb\u03b7\u03bc\u03ad\u03c1\u03b1"]),
            "onboarding_order": 6,
        },
        {
            "type": "choose_word",
            "greek": hello, "english": "hello", "prompt": "hello",
            "answer": hello,
            "choices": [hello, "\u03ba\u03b1\u03c6\u03ad\u03c2", "\u03c3\u03ae\u03bc\u03b5\u03c1\u03b1", "\u03c0\u03cc\u03bb\u03b7"],
            "audio": True,
            "onboarding_order": 7,
        },
        {
            "type": "fill_blank",
            "greek": from_word, "english": "from",
            "prompt": "\u0395\u03af\u03bc\u03b1\u03b9 _____ \u03c4\u03b7\u03bd \u0391\u03bc\u03b5\u03c1\u03b9\u03ba\u03ae.",
            "prompt_en": "I am from America.",
            "answer": from_word,
            "choices": [from_word, hello, i_am, my_name],
            "onboarding_order": 8,
        },
    ]
    spoke = [
        {"greek": hello, "english": "hello", "ipa": "\u029da", "level": "A1"},
        {"greek": f"{hello}! {my_name} \u0386\u03bd\u03bd\u03b1",
         "english": "Hi! My name is Anna", "ipa": "", "level": "A1"},
        {"greek": f"{i_am} {from_word} \u03c4\u03b7\u03bd \u0395\u03bb\u03bb\u03ac\u03b4\u03b1",
         "english": "I am from Greece", "ipa": "", "level": "A1"},
        {
            "type": "shadow",
            "greek": f"{hello}! \u03a0\u03ce\u03c2 \u03c3\u03b5 \u03bb\u03ad\u03bd\u03b5; \u2014 {my_name} \u0386\u03bd\u03bd\u03b1, {i_am} {from_word} \u03c4\u03b7\u03bd \u0391\u03b3\u03b3\u03bb\u03af\u03b1.",
            "english": "Hi! What's your name? — I'm Anna, I'm from England.",
            "ipa": "", "level": "A1",
            "prompt": "Shadow the line — speak along as it plays",
        },
        {"greek": f"{my_name}", "english": "my name is", "ipa": "", "level": "A1"},
    ]
    for order, it in enumerate(spoke, start=len(exercises) + 1):
        if isinstance(it, dict) and "type" in it:
            ex = dict(it)
            ex["onboarding_order"] = order
            if "coached" not in ex:
                ex["coached"] = it.get("type") not in ("shadow",)
            exercises.append(ex)
        else:
            exercises.append(_unit1_coached_speak(it, order))
    return exercises


def _unit1_baseline_exercises() -> list:
    items = _unit1_items()
    hello = items[0]["greek"]
    good_morning = items[1]["greek"]
    thanks = items[2]["greek"]
    my_name = items[3]["greek"]
    i_am = items[4]["greek"]
    from_word = items[5]["greek"]

    exercises = [
        {
            "type": "choose_meaning",
            "greek": hello, "english": "hello", "prompt": hello,
            "answer": "hello",
            "choices": ["hello", "coffee", "today", "city"],
            "onboarding_order": 3,
        },
        {
            "type": "choose_word",
            "greek": hello, "english": "hello", "prompt": "hello",
            "answer": hello,
            "choices": [hello, "\u03ba\u03b1\u03c6\u03ad\u03c2", "\u03c3\u03ae\u03bc\u03b5\u03c1\u03b1", "\u03c0\u03cc\u03bb\u03b7"],
            "audio": True,
            "onboarding_order": 4,
        },
        {
            "type": "choose_meaning",
            "greek": thanks, "english": "thank you", "prompt": thanks,
            "answer": "thank you",
            "choices": ["thank you", "goodbye", "water", "from"],
            "onboarding_order": 5,
        },
        {
            "type": "choose_meaning",
            "greek": my_name, "english": "my name is", "prompt": my_name,
            "answer": "my name is",
            "choices": ["my name is", "I want", "how much", "where is"],
            "onboarding_order": 6,
        },
        {
            "type": "choose_word",
            "greek": i_am, "english": "I am", "prompt": "I am",
            "answer": i_am,
            "choices": [i_am, from_word, thanks, hello],
            "audio": True,
            "onboarding_order": 7,
        },
        {
            "type": "fill_blank",
            "greek": from_word, "english": "from",
            "prompt": "\u0395\u03af\u03bc\u03b1\u03b9 _____ \u03c4\u03b7\u03bd \u0391\u03bc\u03b5\u03c1\u03b9\u03ba\u03ae.",
            "prompt_en": "I am from America.",
            "answer": from_word,
            "choices": [from_word, hello, i_am, thanks],
            "onboarding_order": 8,
        },
    ]
    if items[:4]:
        for order, it in enumerate(items[:4], start=len(exercises) + 1):
            exercises.append(_unit1_coached_speak(it, order))
    return exercises


def _unit1_pronunciation_exercises() -> list:
    # ponytail: the "Alphabet & First Sounds" node must drill sounds, not greeting
    # vocab. Targets the four tricky A1 consonants + the γεια glide + stress, reusing
    # existing exercise types (no new renderer). Mirrors vault note A1-U01-N001.
    exercises = [
        {
            "type": "choose_meaning",
            "greek": "γάλα", "english": "milk", "ipa": "ˈɣala", "audio": True,
            "prompt": "Which sound does γ make in γάλα?",
            "answer": "soft voiced /ɣ/ (a gentle 'gh')",
            "choices": ["soft voiced /ɣ/ (a gentle 'gh')", "a hard English 'g'",
                        "a 'k' sound", "an 'ng' sound"],
            "feedback": "Before α/ο/ου, γ is a soft /ɣ/ — never a hard English g.",
            "onboarding_order": 3,
        },
        {
            # The node's profiled error (pronunciation.ja_deletion): γ before ε/ι is the
            # /ʝ/ glide, and γεια is one syllable — learners drop it or harden it to "ga".
            "type": "choose_meaning",
            "greek": "γεια", "english": "hi", "ipa": "ʝa", "audio": True,
            "prompt": "How does γ sound in γεια (and how many syllables)?",
            "answer": "a soft 'y' glide /ʝ/ — one syllable",
            "choices": ["a soft 'y' glide /ʝ/ — one syllable", "a hard English 'g'",
                        "a silent/dropped start", "a 'j' as in 'jam'"],
            "feedback": "Before ε/ι, γ softens to /ʝ/ (like 'y'). γεια = one syllable /ʝa/ — "
                        "don't drop the start and don't say a hard 'g'.",
            "onboarding_order": 4,
        },
        {
            "type": "choose_meaning",
            "greek": "χάρτης", "english": "map", "ipa": "ˈxartis", "audio": True,
            "prompt": "How is χ pronounced in χάρτης?",
            "answer": "an airy 'loch' /x/",
            "choices": ["an airy 'loch' /x/", "like English 'k'", "like 'sh'", "silent"],
            "feedback": "χ before α/ο/ου = airy /x/ like 'loch'; before ε/ι it softens to /ç/ (χέρι).",
            "onboarding_order": 5,
        },
        {
            "type": "choose_word",
            "greek": "θ", "english": "th as in 'think'",
            "prompt": "Which letter spells the 'th' in 'think'?",
            "answer": "θ",
            "choices": ["θ", "δ", "τ", "ζ"],
            "feedback": "θ = /θ/ (think); δ = /ð/ (this). Neither is a stop — not 't' or 'd'.",
            "onboarding_order": 6,
        },
        {
            # Balance the θ item: δ is the other "th" and its own profiled error
            # (produced as a hard stop 'd' instead of the /ð/ fricative).
            "type": "choose_meaning",
            "greek": "δρόμος", "english": "road", "ipa": "ˈðromos", "audio": True,
            "prompt": "How is δ pronounced in δρόμος?",
            "answer": "the 'th' in 'this' /ð/",
            "choices": ["the 'th' in 'this' /ð/", "a hard 'd'", "the 'th' in 'think'", "a 'z'"],
            "feedback": "δ is the soft 'th' in 'this' /ð/ — a fricative, never a hard stop 'd'.",
            "onboarding_order": 7,
        },
        {
            # Spec step 4: letter-level decoding — spell the /m/ inside καλημέρα.
            "type": "fill_blank",
            "greek": "καλημέρα", "english": "good morning",
            "prompt": "Add the missing letter: καλη_____έρα",
            "prompt_en": "good morning",
            "answer": "μ",
            "choices": ["μ", "ν", "β", "π"],
            "feedback": "μ = /m/. The word is καλη-μέ-ρα; keep the stress on μέ.",
            "onboarding_order": 8,
        },
        {
            "type": "choose_meaning",
            "greek": "καλημέρα", "english": "good morning", "ipa": "kaliˈmera", "audio": True,
            "prompt": "Where does the stress (τόνος) fall in καλημέρα?",
            "answer": "καλη-ΜΕ-ρα",
            "choices": ["καλη-ΜΕ-ρα", "ΚΑ-λη-με-ρα", "κα-ΛΗ-με-ρα", "καλη-με-ΡΑ"],
            "feedback": "The τόνος marks the stress: καλημέρα → καλη-ΜΕ-ρα.",
            "onboarding_order": 9,
        },
    ]
    spoke = [
        {"greek": "γεια", "english": "hello", "ipa": "ʝa", "level": "A1"},
        {"greek": "γάλα", "english": "milk", "ipa": "ˈɣala", "level": "A1"},
        {"greek": "χέρι", "english": "hand", "ipa": "ˈçeri", "level": "A1"},
        {"greek": "θάλασσα", "english": "sea", "ipa": "ˈθalasa", "level": "A1"},
        {"greek": "δρόμος", "english": "road", "ipa": "ˈðromos", "level": "A1"},
        {"greek": "ευχαριστώ", "english": "thank you", "ipa": "efxariˈsto", "level": "A1"},
    ]
    for order, it in enumerate(spoke, start=len(exercises) + 1):
        exercises.append(_unit1_coached_speak(it, order))
    # Spec step 10 capstone: say the whole seed line, hitting all three targets.
    exercises.append({
        "type": "shadow",
        "greek": "Γεια σου! Καλημέρα, ευχαριστώ!",
        "english": "Hi! Good morning, thank you!",
        "ipa": "ʝa su · kaliˈmera · efxariˈsto",
        "level": "A1",
        "prompt": "Shadow the whole line — /ʝ/ in γεια, stress καλη-ΜΕ-ρα, airy χ + 'ef' in ευχαριστώ.",
        "coached": True,
        "feedback_mode": "coached_pronunciation",
        "counts_for_mastery": False,
    })
    # Single source of truth for ordering: items run 3..N after the two shared
    # warmups (orders 1-2). Prevents collisions when item counts change.
    for n, e in enumerate(exercises, start=3):
        e["onboarding_order"] = n
    return exercises


_KIND_EXERCISES = {
    "pronunciation": _unit1_pronunciation_exercises,
    "sentence_builder": _unit1_sentence_builder_exercises,
    "conversation_challenge": _unit1_conversation_challenge_exercises,
}


def _unit1_onboarding_exercises(kind: str, caption: str) -> list:
    warmup = _unit1_shared_warmup()
    builder = _KIND_EXERCISES.get(kind)
    if builder:
        return warmup + builder()
    baseline = _unit1_baseline_exercises()
    if kind not in _SPEAKING_KINDS:
        baseline = [e for e in baseline if e.get("type") not in ("speak", "shadow")]
    return warmup + baseline


def _speak_step(it: dict) -> dict:
    return {
        "type": "speak",
        "greek": it["greek"],
        "english": it["english"],
        "ipa": it.get("ipa", ""),
        "level": it.get("level", "A1"),
    }


# A small Greek-A1 word → emoji map so picture_choice can show a picture cue
# (no English crutch). Falls back to a generic audio cue when unknown.
_PICTURE_EMOJI = {
    "coffee": "☕", "καφές": "☕", "water": "💧", "νερό": "💧", "house": "🏠",
    "σπίτι": "🏠", "dog": "🐶", "σκύλος": "🐶", "cat": "🐱", "γάτα": "🐱",
    "sun": "☀", "ήλιος": "☀", "book": "📖", "βιβλίο": "📖", "bread": "🍞",
    "ψωμί": "🍞", "wine": "🍷", "κρασί": "🍷", "hello": "👋", "γεια": "👋",
    "thank you": "🙏", "ευχαριστώ": "🙏", "car": "🚗", "αυτοκίνητο": "🚗",
}


def _emoji_for(it: dict) -> str:
    for key in (it.get("english", ""), it.get("greek", "")):
        hit = _PICTURE_EMOJI.get((key or "").strip().lower())
        if hit:
            return hit
    return "🔊"  # fall back to an audio cue ("hear it, pick the word")


def _other_greek(items: list, exclude: str, n: int = 3) -> list:
    out = [it["greek"] for it in items if it.get("greek") and it["greek"] != exclude]
    return out[:n]


def _dictation_step(it: dict) -> dict:
    """Type what you hear → listening + spelling (accent-tolerant exact_match)."""
    return {
        "type": "dictation",
        "greek": it["greek"],
        "english": it.get("english", ""),
        "ipa": it.get("ipa", ""),
        "prompt": "Type what you hear",
        "answer": it["greek"],
        "audio": True,
    }


def _match_pairs_step(items: list) -> dict | None:
    """Fast word ↔ meaning matching → vocabulary_mastery. Needs ≥3 pairs."""
    pairs = [{"greek": it["greek"], "english": it["english"]}
             for it in items if it.get("greek") and it.get("english")]
    if len(pairs) < 3:
        return None
    return {
        "type": "match_pairs",
        "prompt": "Match each word to its meaning",
        "pairs": pairs[:5],
    }


def _picture_choice_step(it: dict, items: list) -> dict:
    """Image ↔ word, no English crutch → vocabulary_mastery (supports Phase 1)."""
    return {
        "type": "picture_choice",
        "greek": it["greek"],
        "english": it.get("english", ""),
        "image": _emoji_for(it),
        "prompt": "Pick the Greek word",
        "answer": it["greek"],
        "choices": _shuffled([it["greek"], *_other_greek(items, it["greek"], 3)]),
        "audio": True,
    }


def _dialogue_cloze_step(it: dict, items: list) -> dict:
    """Fill the blank inside a multi-turn exchange → grammar + discourse sense."""
    greek = it["greek"]
    english = it.get("english", "")
    prompt = f"Reply with the Greek for “{english}”." if english else "Complete the reply"
    return {
        "type": "dialogue_cloze",
        "greek": greek,
        "english": english,
        "turns": [
            {"speaker": "Α", "text": "Γεια σου! Τι θα ήθελες;"},
            {"speaker": "Β", "text": "_____"},
        ],
        "prompt": prompt,
        "prompt_en": english,
        "answer": greek,
        "choices": _shuffled([greek, *_other_greek(items, greek, 3)]),
    }


def _comprehension_step(passage: dict, items: list, modality: str = "read") -> dict:
    """Read/listen to a passage, answer a question → reading/listening mastery.
    The engine behind the Story shape."""
    target = items[0] if items else {"greek": "γεια", "english": "hello"}
    return {
        "type": "comprehension",
        "modality": modality,
        "passage_el": passage.get("el", ""),
        "passage_en": passage.get("en", ""),
        "prompt": f"What does “{target['greek']}” mean here?",
        "answer": target.get("english", ""),
        "choices": _shuffled([
            target.get("english", ""),
            *[it.get("english", "") for it in items[1:4] if it.get("english")],
        ]) or [target.get("english", "")],
    }


def _listening_comprehension_step(items: list) -> dict:
    """Hear Greek, choose meaning → pure listening mastery.  Reuses the existing
    TTS pipeline (the frontend plays audio for items tagged ``audio: true``)."""
    target = items[0] if items else {"greek": "γεια", "english": "hello"}
    distractors = [it.get("english", "") for it in items[1:4] if it.get("english")]
    return {
        "type": "listening_comprehension",
        "greek": target["greek"],
        "english": target.get("english", ""),
        "ipa": target.get("ipa", ""),
        "prompt": "What does the speaker say? Listen and choose.",
        "answer": target.get("english", ""),
        "audio": True,
        "modality": "listen",
        "choices": _shuffled([target.get("english", ""), *distractors]),
    }


def _shadow_step(it: dict) -> dict:
    """Speak *along* in real time (distinct from repeat) → prosody via GOP."""
    return {
        "type": "shadow",
        "greek": it["greek"],
        "english": it.get("english", ""),
        "ipa": it.get("ipa", ""),
        "level": it.get("level", "A1"),
        "prompt": "Shadow the line — speak along as it plays",
    }


def _new_concept_exercises(items: list, curriculum: dict, kind: str) -> list:
    """The original full teach-and-practice shape, now also seeding the input-half
    types: a picture choice (low affective filter), a dictation, and a matching
    set. Plus spoken steps for speaking nodes."""
    exercises = build_exercises(items, curriculum)
    if items:
        exercises.append(_picture_choice_step(items[0], items))
        exercises.append(_dictation_step(items[1] if len(items) > 1 else items[0]))
        exercises.append(_listening_comprehension_step(items[:3]))
    pairs = _match_pairs_step(items)
    if pairs:
        exercises.append(pairs)
    if kind in _SPEAKING_KINDS:
        exercises.extend(_speak_step(it) for it in items[:4])
    return exercises


def _consolidation_exercises(items: list, curriculum: dict, kind: str) -> list:
    """Lighter teaching (only the first couple of learn cards), mostly production
    + a matching warm-up + a dictation across a smaller set of recent items, with
    one spoken step where the node kind is spoken. Used for review nodes too."""
    items = items[:4]
    built = build_exercises(items, curriculum)
    learns = [e for e in built if e.get("type") == "learn"][:2]
    checks = [e for e in built if e.get("type") != "learn"]
    exercises = learns + checks
    pairs = _match_pairs_step(items)
    if pairs:
        exercises.append(pairs)
    if items:
        exercises.append(_dictation_step(items[0]))
        exercises.append(_listening_comprehension_step(items[:3]))
    if kind in _SPEAKING_KINDS and items:
        exercises.append(_speak_step(items[0]))
    return exercises


def _story_passage(items: list, curriculum: dict, caption: str) -> dict:
    """Build a short comprehensible-input passage (deterministic; no read-path
    LLM). Prefers real curriculum sentences that use the target words, then the
    enriched example sentences, then a simple stitch of the words themselves."""
    targets = {_normalize(it.get("greek", "")) for it in items if it.get("greek")}
    el_lines, en_lines = [], []
    for s in (curriculum or {}).get("sentences", []) or []:
        greek = (s.get("greek") or s.get("text") or "").strip()
        if not greek or not _has_greek(greek):
            continue
        if any(t and t in _normalize(greek) for t in targets):
            el_lines.append(greek)
            en_lines.append((s.get("english") or s.get("translation") or "").strip())
        if len(el_lines) >= 3:
            break
    if not el_lines:
        for it in items[:3]:
            greek, english = it.get("greek", ""), it.get("english", "")
            if greek:
                el_lines.append(f"{greek[0].upper()}{greek[1:]}.")
                en_lines.append(f"{english}." if english else "")
    return {
        "el": " ".join(el_lines).strip() or "Καλημέρα! Με λένε Άννα.",
        "en": " ".join(l for l in en_lines if l).strip() or "Good morning! My name is Anna.",
    }


def _story_exercises(items: list, curriculum: dict, caption: str, kind: str) -> list:
    """Comprehensible input: a narrative/dialogue card to read for meaning, then
    comprehension + target-item checks. Lower spoken requirement (no gated mic)."""
    items = items[:4]
    passage = _story_passage(items, curriculum, caption)
    story_card = {
        "type": "learn",
        "story": True,
        "greek": passage["el"],
        "english": passage["en"],
        "note": "Read the passage for meaning, then answer the checks.",
        "level": "A1",
        "example_el": "",
        "example_en": "",
        "ipa": "",
        "pos": "",
    }
    # Comprehension is the engine behind the Story shape (read-modality here).
    return [story_card, _comprehension_step(passage, items, "read"), *build_exercises(items, curriculum)]


def _conversation_exercises(items: list, curriculum: dict, kind: str) -> list:
    """A short teach, then an extended spoken roleplay core (heavier output):
    a dialogue cloze for discourse sense + shadowing for prosody."""
    items = items[:4]
    built = build_exercises(items[:3], curriculum)
    learns = [e for e in built if e.get("type") == "learn"][:2]
    checks = [e for e in built if e.get("type") != "learn"][:3]
    extras = []
    if items:
        extras.append(_dialogue_cloze_step(items[0], items))
    speak = [_speak_step(it) for it in items[:3]]
    if items:
        speak.append(_shadow_step(items[0]))
    return learns + checks + extras + speak


SHAPE_BUILDERS = {
    "new_concept": _new_concept_exercises,
    "consolidation": _consolidation_exercises,
    "story": _story_exercises,
    "conversation_heavy": _conversation_exercises,
}


def build_node_exercises(kind: str, caption: str, curriculum: dict, unit_id: str = "",
                         shape: str | None = None, node_key: str = "") -> list:
    """Build an interactive lesson for one Learn Path node, following its
    ``lesson_shape``. Always returns a usable set (LLM-enriched when available).
    Unit 1 keeps its coached onboarding lesson regardless of shape."""
    if is_onboarding_unit(unit_id):
        return [exercise_types.attach_metadata(e) for e in _unit1_onboarding_exercises(kind, caption)]

    curated = curated_node_exercises(node_key, kind, caption, curriculum, unit_id=unit_id, shape=shape)
    if curated:
        return [exercise_types.attach_metadata(e) for e in curated]

    shape = shape or lesson_shapes.default_shape_for_kind(kind)
    items = _vocab_for_topic(caption, curriculum, n=6)
    if not items:
        items = [{"greek": "γεια", "english": "hi", "ipa": "ʝa", "level": "A1"}]

    if shape == "story":
        exercises = _story_exercises(items, curriculum, caption, kind)
    else:
        builder = SHAPE_BUILDERS.get(shape, _new_concept_exercises)
        exercises = builder(items, curriculum, kind)
    return [exercise_types.attach_metadata(e) for e in exercises]
