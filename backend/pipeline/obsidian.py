"""Write conversation reports and a running learner profile into the Obsidian vault.

These write Markdown files directly to the filesystem (Obsidian indexes them on
focus) — robust and backend-driven, so reports are produced even when the
Obsidian app/CLI isn't running. Files use Obsidian conventions: YAML frontmatter,
callouts, wikilinks, and a copy-paste prompt block for a stronger external model.
"""
import json
import re
from datetime import datetime
from pathlib import Path

from config import settings

_ILLEGAL = re.compile(r'[\\/:*?"<>|]+')


def _conv_dir() -> Path:
    return Path(settings.obsidian_vault_path) / settings.obsidian_subfolder / "Conversations"


def _profile_path() -> Path:
    return Path(settings.obsidian_vault_path) / settings.obsidian_subfolder / "Learner Profile.md"


def _safe(text: str) -> str:
    return _ILLEGAL.sub("-", (text or "").strip()).strip(" .-") or "conversation"


def _parse_dt(value: str) -> datetime:
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(value, fmt)
        except (ValueError, TypeError):
            continue
    return datetime.now()


def conversation_note_name(convo: dict) -> str:
    """Deterministic note basename (no extension) so the profile can wikilink it."""
    dt = _parse_dt(convo.get("started_at") or "")
    title = _safe(convo.get("scenario_title") or "Conversation")
    return f"{dt:%Y-%m-%d %H%M} — {title}"


def write_conversation_report(convo: dict, report: dict) -> str:
    """Write a single conversation report note and return its absolute path."""
    folder = _conv_dir()
    folder.mkdir(parents=True, exist_ok=True)
    name = conversation_note_name(convo)
    path = folder / f"{name}.md"

    turns = convo.get("turns") or []
    pron = report.get("overall_pronunciation", report.get("overall", 0))
    grammar = report.get("grammar_score", 0)
    syntax = report.get("sentence_structure_score", 0)
    vocab = report.get("vocabulary_range", "—")

    # Structured payload for a stronger model to analyse further.
    payload = {
        "scenario": convo.get("scenario_title"),
        "persona": convo.get("persona"),
        "scores": {
            "pronunciation": pron, "grammar": grammar,
            "sentence_structure": syntax, "vocabulary_range": vocab,
        },
        "transcript": [
            {
                "role": t.get("role"),
                "text": t.get("text_el"),
                "english": t.get("text_en"),
                "heard": t.get("heard"),
                "pronunciation": t.get("pron_score"),
                "phoneme_errors": t.get("errors"),
            }
            for t in turns
        ],
        "local_analysis": {k: report.get(k) for k in
                           ("summary_el", "summary_en", "strengths", "weaknesses",
                            "grammar_corrections", "phrasing_notes", "targets")},
    }

    lines = []
    lines.append("---")
    lines.append(f"title: {name}")
    lines.append(f"date: {datetime.now():%Y-%m-%d %H:%M}")
    lines.append("type: greek-conversation")
    lines.append(f"scenario: {convo.get('scenario_title', '')}")
    lines.append(f"persona: {convo.get('persona', 'Eleni')}")
    lines.append(f"pronunciation: {pron}")
    lines.append(f"grammar: {grammar}")
    lines.append(f"sentence_structure: {syntax}")
    lines.append(f"vocabulary: {vocab}")
    lines.append("tags: [project/greekphone, conversation, greek]")
    lines.append("---")
    lines.append("")
    lines.append(f"# {convo.get('scenario_title', 'Συνομιλία')}")
    lines.append("")
    lines.append("> [!abstract] Σύνοψη / Summary")
    lines.append(f"> {report.get('summary_el', '')}")
    lines.append(f">")
    lines.append(f"> *{report.get('summary_en', '')}*")
    lines.append("")
    lines.append("## Βαθμολογία / Scores")
    lines.append("")
    lines.append("| | |")
    lines.append("|---|---|")
    lines.append(f"| Προφορά / Pronunciation | **{pron}%** |")
    lines.append(f"| Σύνταξη / Sentence structure | **{syntax}%** |")
    lines.append(f"| Γραμματική / Grammar | **{grammar}%** |")
    lines.append(f"| Λεξιλόγιο / Vocabulary | **{vocab}** |")
    lines.append("")

    lines.append("## Μεταγραφή / Transcript")
    lines.append("")
    for t in turns:
        who = "**Εσύ**" if t.get("role") == "user" else f"**{convo.get('persona', 'Eleni')}**"
        el = t.get("text_el") or t.get("heard") or ""
        en = f" — *{t.get('text_en')}*" if t.get("text_en") else ""
        score = ""
        if t.get("role") == "user" and t.get("pron_score") is not None:
            score = f"  `{round(t['pron_score'])}%`"
        lines.append(f"- {who}: {el}{en}{score}")
        errs = t.get("errors") or []
        if errs:
            pretty = ", ".join(f"{e.get('produced','∅')}→{e.get('expected','∅')}" for e in errs[:6])
            lines.append(f"    - φθόγγοι / phonemes: {pretty}")
    lines.append("")

    def _bullets(title, items):
        if not items:
            return
        lines.append(f"## {title}")
        lines.append("")
        for it in items:
            lines.append(f"- {it}")
        lines.append("")

    _bullets("Δυνατά σημεία / Strengths", report.get("strengths"))
    _bullets("Προς βελτίωση / To improve", report.get("weaknesses"))

    corrections = report.get("grammar_corrections") or []
    if corrections:
        lines.append("## Διορθώσεις / Corrections")
        lines.append("")
        lines.append("| Είπες / You said | Καλύτερα / Better | Γιατί / Why |")
        lines.append("|---|---|---|")
        for c in corrections:
            lines.append(f"| {c.get('said','')} | {c.get('better','')} | {c.get('why','')} |")
        lines.append("")

    _bullets("Φράσεις / Phrasing", report.get("phrasing_notes"))
    _bullets("Στόχοι / Targets", report.get("targets"))

    lines.append("## 🔁 Prompt for a stronger model")
    lines.append("")
    lines.append("> [!tip] Copy the block below into a more powerful AI model for deeper analysis.")
    lines.append("")
    lines.append("````text")
    lines.append("You are an expert Modern Greek tutor. Analyse this practice conversation by a")
    lines.append("learner racing toward fluency. Focus on: recurring grammar/syntax errors, how to")
    lines.append("phrase things more naturally, pronunciation patterns, and the 3 highest-leverage")
    lines.append("things to drill next. Answer in Modern Greek with an English gloss. Data:")
    lines.append("")
    lines.append(json.dumps(payload, ensure_ascii=False, indent=2))
    lines.append("````")
    lines.append("")
    lines.append("## 🧠 External analysis (paste here)")
    lines.append("")
    lines.append("> [!note] Paste the stronger model's response here.")
    lines.append("> ")
    lines.append("")
    lines.append("---")
    lines.append("See also: [[Learner Profile]]")
    lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)


def update_learner_profile(progress: dict, conversations: list) -> str:
    """(Re)write the aggregate Learner Profile note and return its path."""
    path = _profile_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    avg = progress.get("avg_score", 0) or 0
    level = _estimate_level(avg)
    weak_cats = [r.get("category") for r in (progress.get("by_category") or [])
                 if r.get("category")][:6]
    top_errors = progress.get("top_phoneme_errors", [])[:8]

    convos = conversations or []
    convo_lines = []
    for c in convos[:20]:
        name = conversation_note_name(c)
        score = c.get("overall_score")
        score_txt = f" — {round(score)}%" if isinstance(score, (int, float)) and score else ""
        convo_lines.append(f"- [[{name}]]{score_txt}")

    summary = _profile_summary(progress, level)

    lines = []
    lines.append("---")
    lines.append("title: Learner Profile")
    lines.append("type: greek-learner-profile")
    lines.append(f"updated: {datetime.now():%Y-%m-%d %H:%M}")
    lines.append(f"estimated_level: {level}")
    lines.append(f"avg_pronunciation: {avg}")
    lines.append("tags: [project/greekphone, profile, greek]")
    lines.append("---")
    lines.append("")
    lines.append("# Learner Profile — Greek")
    lines.append("")
    lines.append("> [!abstract] Πού βρίσκομαι / Where I'm at")
    lines.append(f"> {summary}")
    lines.append("")
    lines.append("## Στατιστικά / Stats")
    lines.append("")
    lines.append("| | |")
    lines.append("|---|---|")
    lines.append(f"| Εκτιμώμενο επίπεδο / Estimated level | **{level}** |")
    lines.append(f"| Συνεδρίες / Practice sessions | {progress.get('total_sessions', 0)} |")
    lines.append(f"| Μέση προφορά / Avg pronunciation | {avg}% |")
    lines.append(f"| Σερί / Streak (days) | {progress.get('streak_days', 0)} |")
    lines.append("")
    if weak_cats:
        lines.append("## Αδύναμες κατηγορίες / Weak categories")
        lines.append("")
        for c in weak_cats:
            lines.append(f"- {c}")
        lines.append("")
    if top_errors:
        lines.append("## Συχνά λάθη φθόγγων / Recurring phoneme errors")
        lines.append("")
        for e in top_errors:
            lines.append(f"- `{e.get('pattern','')}` ×{e.get('count', 0)}")
        lines.append("")
    if convo_lines:
        lines.append("## Πρόσφατες συνομιλίες / Recent conversations")
        lines.append("")
        lines.extend(convo_lines)
        lines.append("")
    lines.append("## 🔁 Prompt for a stronger model")
    lines.append("")
    lines.append("> [!tip] Paste this into a powerful model to get a full level assessment & study plan.")
    lines.append("")
    lines.append("````text")
    lines.append("You are an expert Modern Greek tutor and assessor. Based on this learner's")
    lines.append("aggregate data and their linked conversation reports, estimate their CEFR level,")
    lines.append("identify the patterns holding them back, and produce a concrete 1-week plan to")
    lines.append("push them toward fluency. Answer in Modern Greek with an English gloss. Data:")
    lines.append("")
    lines.append(json.dumps({
        "estimated_level": level,
        "progress": progress,
        "recent_conversations": [
            {"title": c.get("scenario_title"), "score": c.get("overall_score")}
            for c in convos[:20]
        ],
    }, ensure_ascii=False, indent=2))
    lines.append("````")
    lines.append("")
    lines.append("## 🧠 External assessment (paste here)")
    lines.append("")
    lines.append("> [!note] Paste a stronger model's level assessment + study plan here.")
    lines.append("> ")
    lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)


def _estimate_level(avg_score: float) -> str:
    # Coarse heuristic from pronunciation average; the real call is left to a
    # stronger external model via the prompt block above.
    if avg_score >= 90:
        return "B2"
    if avg_score >= 80:
        return "B1"
    if avg_score >= 65:
        return "A2"
    if avg_score > 0:
        return "A1"
    return "A0"


def _profile_summary(progress: dict, level: str) -> str:
    sessions = progress.get("total_sessions", 0)
    avg = progress.get("avg_score", 0)
    if not sessions:
        return "Νέα αρχή — κάνε μερικές συνομιλίες για να χτιστεί το προφίλ. / Fresh start — do a few conversations to build this profile."
    return (f"~{level} με μέση προφορά {avg}% σε {sessions} συνεδρίες. "
            f"/ Around {level} with {avg}% average pronunciation across {sessions} sessions.")


def export_mastery_snapshot() -> str:
    """Write a 1-way snapshot of dimensional mastery states to the Obsidian vault."""
    path = Path(settings.obsidian_vault_path) / settings.obsidian_subfolder / "Mastery Snapshot.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    
    from database import get_db
    conn = get_db()
    c = conn.cursor()
    
    dimensions = ["vocabulary", "grammar", "pronunciation", "listening", "speaking", "reading", "writing"]
    lines = []
    lines.append("---")
    lines.append("title: Mastery Snapshot")
    lines.append(f"updated: {datetime.now():%Y-%m-%d %H:%M}")
    lines.append("tags: [project/greekphone, memory]")
    lines.append("---")
    lines.append("")
    lines.append("# Dimensional Mastery Snapshot")
    lines.append("")
    lines.append("> [!note] Αυτοματοποιημένη αναφορά / Automated Report")
    lines.append("> This is a 1-way export from the app's SQLite memory. Editing this file will not change the app's memory.")
    lines.append("")
    
    for dim in dimensions:
        try:
            items = c.execute(f"SELECT concept_tag, stability, state, last_score FROM mastery_{dim} ORDER BY stability ASC LIMIT 10").fetchall()
            if items:
                lines.append(f"## {dim.capitalize()}")
                lines.append("")
                lines.append("| Concept | Stability | State | Last Score |")
                lines.append("|---|---|---|---|")
                for it in items:
                    lines.append(f"| `{it['concept_tag']}` | {round(it['stability'], 2)} | {it['state']} | {it['last_score']}% |")
                lines.append("")
        except Exception as e:
            print(f"[obsidian] Failed to query mastery_{dim}: {e}")
            
    conn.close()
    
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)
