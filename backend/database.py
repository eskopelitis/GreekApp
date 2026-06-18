import sqlite3
import json
from datetime import datetime, date, timezone
from config import settings
from fsrs import Card, Rating, Scheduler


_SQLITE_BUSY_TIMEOUT_MS = 30000


def get_db():
    conn = sqlite3.connect(settings.database_path, timeout=_SQLITE_BUSY_TIMEOUT_MS / 1000)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute(f"PRAGMA busy_timeout={_SQLITE_BUSY_TIMEOUT_MS}")
    except sqlite3.Error:
        pass
    return conn


_DIMENSION_KEY = {
    "vocabulary_mastery": "vocabulary",
    "grammar_mastery": "grammar",
    "pronunciation_mastery": "pronunciation",
    "sentence_structure_mastery": "grammar",
    "conversation_mastery": "speaking",
    "listening_mastery": "listening",
    "reading_mastery": "reading",
    "writing_mastery": "writing",
}

_MASTERY_DIMENSIONS = ("vocabulary", "grammar", "pronunciation", "listening", "speaking", "reading", "writing")


def _dimension_key(dimension: str | None) -> str:
    clean = str(dimension or "").strip().lower()
    if clean in _DIMENSION_KEY:
        return _DIMENSION_KEY[clean]
    if clean.endswith("_mastery"):
        return clean[:-8]
    return clean


def _row_get(row, key: str, default=None):
    if row is None:
        return default
    if isinstance(row, dict):
        return row.get(key, default)
    try:
        return row[key]
    except (KeyError, IndexError, TypeError):
        return default


def _rating_from_score(score: float) -> Rating:
    if score >= 86:
        return Rating.Easy
    if score >= 66:
        return Rating.Good
    if score >= 31:
        return Rating.Hard
    return Rating.Again


def _parse_review_time(value, fallback: datetime) -> datetime:
    try:
        parsed = datetime.fromisoformat(str(value))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed
    except (ValueError, TypeError):
        return fallback


def _fsrs_state_snapshot(row) -> dict:
    if row is None:
        return {}
    return {
        "stability": float(_row_get(row, "stability", 0) or 0),
        "difficulty": float(_row_get(row, "difficulty", 0) or 0),
        "state": int(_row_get(row, "state", 0) or 0),
        "step": int(_row_get(row, "step", 0) or 0),
        "last_review_at": _row_get(row, "last_review_at"),
        "lapses": int(_row_get(row, "lapses", 0) or 0),
        "next_review": _row_get(row, "next_review"),
        "attempts": int(_row_get(row, "attempts", _row_get(row, "total_attempts", 0)) or 0),
        "production_attempts": int(_row_get(row, "production_attempts", 0) or 0),
        "last_score": float(_row_get(row, "last_score", 0) or 0),
    }


def _fsrs_review(row, score: float) -> dict:
    """Review one FSRS card row and return the next durable card state."""
    score = max(0.0, min(100.0, float(score or 0)))
    rating = _rating_from_score(score)
    now = datetime.now(timezone.utc)
    scheduler = Scheduler()

    stability = float(_row_get(row, "stability", 0) or 0)
    state = int(_row_get(row, "state", 0) or 0)
    if row is not None and stability > 0 and state > 0:
        due = _parse_review_time(_row_get(row, "next_review") or _row_get(row, "last_review_at"), now)
        last_review = _parse_review_time(_row_get(row, "last_review_at"), now)
        card = Card(
            due=due,
            stability=stability,
            difficulty=float(_row_get(row, "difficulty", 0) or 0),
            state=state,
            step=int(_row_get(row, "step", 0) or 0),
            last_review=last_review,
        )
        lapses = int(_row_get(row, "lapses", 0) or 0)
    else:
        card = Card()
        lapses = 0

    if rating == Rating.Again:
        lapses += 1

    card, _ = scheduler.review_card(card, rating)
    return {
        "stability": card.stability,
        "difficulty": card.difficulty,
        "state": card.state,
        "step": card.step,
        "last_review_at": now.isoformat(),
        "lapses": lapses,
        "next_review": card.due.isoformat(),
        "last_score": score,
    }


def _migrate_fsrs_columns(c):
    """Add FSRS columns to vocabulary_progress if they don't exist."""
    existing = {r[1] for r in c.execute("PRAGMA table_info(vocabulary_progress)").fetchall()}
    fsrs_cols = [
        ("stability", "REAL DEFAULT 0"),
        ("difficulty", "REAL DEFAULT 0"),
        ("state", "INTEGER DEFAULT 0"),
        ("step", "INTEGER DEFAULT 0"),
        ("last_review_at", "TEXT"),
        ("lapses", "INTEGER DEFAULT 0"),
    ]
    for col, col_def in fsrs_cols:
        if col not in existing:
            c.execute(f"ALTER TABLE vocabulary_progress ADD COLUMN {col} {col_def}")


def init_db():
    conn = get_db()
    c = conn.cursor()

    # Local-first durability + read concurrency. WAL lets the frequent writes from
    # speech scoring, lesson completion, and retention commit without blocking the
    # dashboard's reads (and vice-versa). NORMAL sync is the standard WAL pairing.
    try:
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("PRAGMA synchronous=NORMAL")
    except Exception as exc:  # pragma: no cover - e.g. :memory: databases
        print(f"[db] WAL pragma skipped: {exc}")

    c.execute("""
        CREATE TABLE IF NOT EXISTS practice_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word TEXT NOT NULL,
            word_ipa TEXT,
            user_phonemes TEXT,
            reference_phonemes TEXT,
            score REAL NOT NULL,
            errors TEXT,
            feedback TEXT,
            category TEXT DEFAULT 'general',
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS vocabulary_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word TEXT NOT NULL UNIQUE,
            category TEXT NOT NULL,
            easiness_factor REAL DEFAULT 2.5,
            interval_days INTEGER DEFAULT 0,
            repetitions INTEGER DEFAULT 0,
            next_review TEXT DEFAULT (date('now')),
            last_score REAL DEFAULT 0,
            total_attempts INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # FSRS migration: add scheduling columns if they don't exist
    _migrate_fsrs_columns(c)

    c.execute("""
        CREATE TABLE IF NOT EXISTS daily_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL UNIQUE,
            words_practiced INTEGER DEFAULT 0,
            avg_score REAL DEFAULT 0,
            minutes_practiced INTEGER DEFAULT 0,
            streak_day INTEGER DEFAULT 0
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS settings_store (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS generated_practices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            request TEXT NOT NULL,
            category TEXT DEFAULT 'mixed',
            skill TEXT DEFAULT 'mixed',
            difficulty TEXT DEFAULT 'beginner',
            estimated_minutes INTEGER DEFAULT 15,
            lesson_json TEXT NOT NULL,
            source TEXT DEFAULT 'fallback',
            completed INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now')),
            completed_at TEXT
        )
    """)

    # Home greeting questions â€” each entry-question and the learner's answer, so
    # the avatar can ask something fresh every visit and remember past answers.
    c.execute("""
        CREATE TABLE IF NOT EXISTS home_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            question_en TEXT DEFAULT '',
            category TEXT DEFAULT 'general',
            answer TEXT DEFAULT '',
            asked_at TEXT DEFAULT (datetime('now')),
            answered_at TEXT
        )
    """)

    # LM-generated practice items (adaptive words + generated sentences). Shared
    # store so the Pronunciation Lab and the Sentences generator persist the same way.
    c.execute("""
        CREATE TABLE IF NOT EXISTS generated_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL DEFAULT 'word',
            category TEXT DEFAULT 'general',
            greek TEXT NOT NULL,
            english TEXT DEFAULT '',
            ipa TEXT DEFAULT '',
            transliteration TEXT DEFAULT '',
            sentence TEXT DEFAULT '',
            difficulty TEXT DEFAULT 'beginner',
            source TEXT DEFAULT 'fallback',
            times_practiced INTEGER DEFAULT 0,
            best_score REAL DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # Conversation scenarios the learner can pick or generate.
    c.execute("""
        CREATE TABLE IF NOT EXISTS scenarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            level TEXT DEFAULT 'A1',
            category TEXT DEFAULT 'general',
            persona TEXT DEFAULT 'Eleni',
            opening_line_el TEXT DEFAULT '',
            opening_line_en TEXT DEFAULT '',
            source TEXT DEFAULT 'fallback',
            chosen_count INTEGER DEFAULT 0,
            completed INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # Conversation sessions + their turns.
    c.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scenario_id INTEGER,
            scenario_title TEXT DEFAULT '',
            persona TEXT DEFAULT 'Eleni',
            mode TEXT DEFAULT 'scenario',
            status TEXT DEFAULT 'active',
            overall_score REAL DEFAULT 0,
            report_json TEXT,
            started_at TEXT DEFAULT (datetime('now')),
            ended_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS conversation_turns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            text_el TEXT DEFAULT '',
            text_en TEXT DEFAULT '',
            heard TEXT DEFAULT '',
            pron_score REAL,
            errors_json TEXT,
            audio_path TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # Compact CEFR curriculum brain. These tables intentionally store normalized
    # progress and attempts, not raw curriculum markdown or Obsidian content.
    c.execute("""
        CREATE TABLE IF NOT EXISTS concept_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            concept_tag TEXT NOT NULL UNIQUE,
            level TEXT NOT NULL DEFAULT 'A1',
            section_key TEXT NOT NULL DEFAULT 'overview',
            title TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'learning',
            mastery_score REAL DEFAULT 0,
            attempts INTEGER DEFAULT 0,
            correct_attempts INTEGER DEFAULT 0,
            weak_attempts INTEGER DEFAULT 0,
            review_due INTEGER DEFAULT 0,
            next_review TEXT,
            recent_mistake TEXT DEFAULT '',
            recent_win TEXT DEFAULT '',
            last_attempt_at TEXT,
            updated_at TEXT DEFAULT (datetime('now'))
        )
    """)

        # Legacy concept_mastery dropped, see migration below
    dimensions = list(_MASTERY_DIMENSIONS)
    for dim in dimensions:
        c.execute(f"""
            CREATE TABLE IF NOT EXISTS mastery_{dim} (
                concept_tag TEXT PRIMARY KEY,
                stability REAL DEFAULT 0,
                difficulty REAL DEFAULT 0,
                state INTEGER DEFAULT 0,
                step INTEGER DEFAULT 0,
                last_review_at TEXT,
                lapses INTEGER DEFAULT 0,
                next_review TEXT,
                attempts INTEGER DEFAULT 0,
                production_attempts INTEGER DEFAULT 0,
                last_score REAL DEFAULT 0,
                updated_at TEXT DEFAULT (datetime('now'))
            )
        """)
        c.execute(f"CREATE INDEX IF NOT EXISTS idx_mastery_{dim}_updated ON mastery_{dim}(updated_at)")

    try:
        legacy_exists = c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='concept_mastery'").fetchone()
        if legacy_exists:
            for dim in dimensions:
                c.execute(f"""
                    INSERT INTO mastery_{dim} (concept_tag, stability, difficulty, state, step, last_review_at, lapses, next_review, attempts, production_attempts, last_score, updated_at)
                    SELECT concept_tag, stability, difficulty, state, step, last_review_at, lapses, next_review, attempts, production_attempts, last_score, updated_at
                    FROM concept_mastery
                    WHERE dimension = ?
                    ON CONFLICT(concept_tag) DO NOTHING
                """, (dim,))
            c.execute("DROP TABLE concept_mastery")
            conn.commit()
    except Exception as exc:
        print(f"[db] Migration to dimension tables failed: {exc}")

    try:
        c.execute("DROP VIEW IF EXISTS concept_mastery")
        mastery_union = "\nUNION ALL\n".join(
            f"""
            SELECT concept_tag, '{dim}' AS dimension, stability, difficulty, state, step,
                   last_review_at, lapses, next_review, attempts, production_attempts,
                   last_score, updated_at
            FROM mastery_{dim}
            """
            for dim in dimensions
        )
        c.execute(f"CREATE VIEW IF NOT EXISTS concept_mastery AS {mastery_union}")
    except Exception as exc:
        print(f"[db] concept_mastery compatibility view skipped: {exc}")

    c.execute("""
        CREATE TABLE IF NOT EXISTS curriculum_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            greek TEXT DEFAULT '',
            english TEXT DEFAULT '',
            concept_tag TEXT NOT NULL,
            level TEXT NOT NULL DEFAULT 'A1',
            section_key TEXT DEFAULT 'overview',
            skill_type TEXT DEFAULT 'mixed',
            dimension TEXT DEFAULT '',
            source TEXT DEFAULT '',
            source_id TEXT DEFAULT '',
            user_answer TEXT DEFAULT '',
            correct_answer TEXT DEFAULT '',
            audio_url TEXT DEFAULT '',
            score REAL DEFAULT 0,
            pronunciation_score REAL,
            grammar_score REAL,
            sentence_structure_score REAL,
            vocabulary_level TEXT DEFAULT '',
            phoneme_errors_json TEXT DEFAULT '[]',
            phoneme_scores_json TEXT DEFAULT '{}',
            mistakes_json TEXT DEFAULT '[]',
            time_spent_ms INTEGER,
            fsrs_state_before TEXT DEFAULT '{}',
            fsrs_state_after TEXT DEFAULT '{}',
            correction TEXT DEFAULT '',
            ai_feedback TEXT DEFAULT '',
            provider TEXT DEFAULT 'fallback',
            model TEXT DEFAULT '',
            mastered INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS remediation_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            concept_tag TEXT NOT NULL,
            level TEXT NOT NULL DEFAULT 'A1',
            section_key TEXT DEFAULT 'overview',
            items_json TEXT NOT NULL,
            source TEXT DEFAULT 'fallback',
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS daily_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_date TEXT NOT NULL UNIQUE,
            level TEXT NOT NULL DEFAULT 'A1',
            plan_json TEXT NOT NULL,
            source TEXT DEFAULT 'fallback',
            created_at TEXT DEFAULT (datetime('now')),
            refreshed_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS generated_exercises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cache_key TEXT NOT NULL UNIQUE,
            concept_tag TEXT NOT NULL,
            level TEXT NOT NULL DEFAULT 'A1',
            lesson_json TEXT NOT NULL,
            source TEXT DEFAULT 'fallback',
            provider TEXT DEFAULT 'fallback',
            model TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS graduation_checks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT NOT NULL DEFAULT 'A1',
            next_level TEXT DEFAULT 'A2',
            status TEXT DEFAULT 'active',
            tasks_json TEXT DEFAULT '[]',
            result_json TEXT,
            eligible INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            completed_at TEXT
        )
    """)

    # Media studio â€” pasted songs / video transcripts turned into staged lesson
    # plans. The raw paste + the LLM (or fallback) analysis live here; each item
    # spawns an ordered set of media_lessons the learner unlocks one by one.
    c.execute("""
        CREATE TABLE IF NOT EXISTS media_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL DEFAULT 'song',
            title TEXT NOT NULL DEFAULT '',
            artist TEXT DEFAULT '',
            source_url TEXT DEFAULT '',
            raw_text TEXT DEFAULT '',
            analysis_json TEXT NOT NULL DEFAULT '{}',
            level TEXT DEFAULT 'A1',
            source TEXT DEFAULT 'fallback',
            status TEXT DEFAULT 'ready',
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS media_lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            media_id INTEGER NOT NULL,
            idx INTEGER NOT NULL DEFAULT 0,
            kind TEXT NOT NULL DEFAULT 'vocab',
            title TEXT NOT NULL DEFAULT '',
            payload_json TEXT NOT NULL DEFAULT '{}',
            status TEXT DEFAULT 'locked',
            score REAL DEFAULT 0,
            report_json TEXT DEFAULT '{}',
            completed_at TEXT
        )
    """)

    # Learn Path â€” per-node progress + a cache of the generated interactive
    # lesson for each node, so clicking a node always opens the same lesson and
    # completion persists across sessions.
    c.execute("""
        CREATE TABLE IF NOT EXISTS learn_nodes (
            node_key TEXT PRIMARY KEY,
            unit_id TEXT DEFAULT '',
            kind TEXT DEFAULT 'lesson',
            caption TEXT DEFAULT '',
            status TEXT DEFAULT 'available',
            score REAL DEFAULT 0,
            exercises_json TEXT,
            report_json TEXT DEFAULT '{}',
            source TEXT DEFAULT 'fallback',
            completed_at TEXT,
            updated_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # Derived, rebuildable Home snapshot (one row per learner). This is a cache
    # over the attempt / mastery_* tables â€” never an authoritative source. It can
    # always be rebuilt from those tables with pipeline.learner_state.build_snapshot.
    c.execute("""
        CREATE TABLE IF NOT EXISTS learner_state (
            learner_id TEXT PRIMARY KEY,
            state_json TEXT NOT NULL,
            updated_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # Humane retention layer (streak + earned freezes + daily goal). One row per
    # learner. Deterministic â€” never an LLM input. The streak is the source of
    # truth; the Home snapshot embeds a derived view of it.
    c.execute("""
        CREATE TABLE IF NOT EXISTS retention_state (
            learner_id TEXT PRIMARY KEY,
            streak_count INTEGER DEFAULT 0,
            longest_streak INTEGER DEFAULT 0,
            last_active_date TEXT,
            freezes_available INTEGER DEFAULT 0,
            freezes_earned_total INTEGER DEFAULT 0,
            last_freeze_date TEXT,
            milestones_json TEXT DEFAULT '[]',
            daily_goal TEXT DEFAULT 'clear_due',
            today_event_json TEXT DEFAULT '{}',
            updated_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # Per-exercise evidence â€” every graded exercise result, not just lesson-level
    # summaries. This is the durable record that makes weak-word targeting, repair
    # lessons, pronunciation history, and mastery reports reliable, and ensures a
    # frontend can never silently drop learning evidence (the backend writes it).
    c.execute("""
        CREATE TABLE IF NOT EXISTS exercise_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL DEFAULT 'learn',
            node_key TEXT DEFAULT '',
            unit_id TEXT DEFAULT '',
            concept_tag TEXT DEFAULT '',
            exercise_type TEXT NOT NULL DEFAULT '',
            greek TEXT DEFAULT '',
            prompt TEXT DEFAULT '',
            user_answer TEXT DEFAULT '',
            correct_answer TEXT DEFAULT '',
            score REAL DEFAULT 0,
            correct INTEGER DEFAULT 0,
            scoring_target TEXT DEFAULT '',
            mastery_dimension TEXT DEFAULT '',
            counts_for_mastery INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    c.execute("CREATE INDEX IF NOT EXISTS idx_exattempt_node ON exercise_attempts(node_key)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_exattempt_greek ON exercise_attempts(greek)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_exattempt_dim ON exercise_attempts(mastery_dimension)")

    # Served-item registry â€” exact item identity for cross-lesson de-duplication.
    # This is deliberately separate from attempts: an item can be served even if
    # the learner closes the lesson before answering it.
    c.execute("""
        CREATE TABLE IF NOT EXISTS served_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL DEFAULT 'local',
            fingerprint TEXT NOT NULL,
            concept_tag TEXT DEFAULT '',
            dimension TEXT DEFAULT '',
            exercise_type TEXT DEFAULT '',
            lesson_id TEXT DEFAULT '',
            outcome TEXT DEFAULT 'served',
            served_at TEXT DEFAULT (datetime('now'))
        )
    """)
    c.execute("CREATE INDEX IF NOT EXISTS idx_served_fp_user ON served_items(user_id, fingerprint)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_served_lesson ON served_items(lesson_id)")

    # Media exposures â€” junction table tracking which songs/videos taught which
    # words, so media vocabulary can enter the main FSRS pool without duplication.
    c.execute("""
        CREATE TABLE IF NOT EXISTS media_exposures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vocabulary_word TEXT NOT NULL,
            media_id INTEGER NOT NULL,
            lemma TEXT DEFAULT '',
            pos TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now')),
            UNIQUE(vocabulary_word, media_id)
        )
    """)
    c.execute("CREATE INDEX IF NOT EXISTS idx_mediaexp_word ON media_exposures(vocabulary_word)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_mediaexp_media ON media_exposures(media_id)")

    # Mistakes â€” single canonical error store. Every grammar, pronunciation,
    # or lexical error from any source (conversation, lesson, check) lives here.
    # ``remediation_queue`` becomes a derived view over unresolved rows (Phase 7).
    c.execute("""
        CREATE TABLE IF NOT EXISTS mistakes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT DEFAULT 'default',
            attempt_id INTEGER,
            concept_tag TEXT DEFAULT '',
            dimension TEXT DEFAULT '',
            error_type TEXT NOT NULL DEFAULT '',
            expected_form TEXT DEFAULT '',
            actual_form TEXT DEFAULT '',
            phoneme TEXT DEFAULT '',
            severity REAL DEFAULT 0.5,
            resolved INTEGER DEFAULT 0,
            resolved_at TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    c.execute("CREATE INDEX IF NOT EXISTS idx_mistakes_concept ON mistakes(concept_tag)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_mistakes_resolved ON mistakes(resolved)")

    # Session context â€” last-session signal so Study Next can adapt (Phase 6).
    c.execute("""
        CREATE TABLE IF NOT EXISTS session_context (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            practiced_concepts_json TEXT DEFAULT '[]',
            dimensions_json TEXT DEFAULT '{}',
            length_seconds INTEGER DEFAULT 0,
            greeting_state TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # Lightweight migrations for columns added after a DB already existed.
    _ensure_column(c, "conversation_turns", "audio_path", "TEXT")
    _ensure_column(c, "media_lessons", "report_json", "TEXT DEFAULT '{}'")
    _ensure_column(c, "learn_nodes", "report_json", "TEXT DEFAULT '{}'")
    _ensure_column(c, "learn_nodes", "lesson_shape", "TEXT DEFAULT 'new_concept'")
    _ensure_column(c, "learn_nodes", "shape_reason", "TEXT DEFAULT ''")

    _ensure_column(c, "curriculum_attempts", "dimension", "TEXT DEFAULT ''")
    _ensure_column(c, "curriculum_attempts", "source", "TEXT DEFAULT ''")
    _ensure_column(c, "curriculum_attempts", "source_id", "TEXT DEFAULT ''")
    _ensure_column(c, "curriculum_attempts", "audio_url", "TEXT DEFAULT ''")
    _ensure_column(c, "curriculum_attempts", "phoneme_scores_json", "TEXT DEFAULT '{}'")
    _ensure_column(c, "curriculum_attempts", "mistakes_json", "TEXT DEFAULT '[]'")
    _ensure_column(c, "curriculum_attempts", "time_spent_ms", "INTEGER")
    _ensure_column(c, "curriculum_attempts", "fsrs_state_before", "TEXT DEFAULT '{}'")
    _ensure_column(c, "curriculum_attempts", "fsrs_state_after", "TEXT DEFAULT '{}'")

    conn.commit()
    conn.close()


def _ensure_column(cursor, table: str, column: str, decl: str) -> None:
    """Add a column if an older database is missing it (idempotent)."""
    cols = {row[1] for row in cursor.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in cols:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {decl}")


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# Learner-state snapshot (derived, rebuildable Home cache)
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def read_learner_state(learner_id: str = "default") -> dict | None:
    """Return the persisted Home snapshot for a learner, or None if absent."""
    import json as _json
    conn = get_db()
    row = conn.execute(
        "SELECT state_json, updated_at FROM learner_state WHERE learner_id = ?",
        (learner_id,),
    ).fetchone()
    conn.close()
    if not row:
        return None
    try:
        state = _json.loads(row["state_json"])
    except (ValueError, TypeError):
        return None
    state["_persisted_at"] = row["updated_at"]
    return state


def write_learner_state(state: dict, learner_id: str = "default") -> None:
    """Persist the derived Home snapshot (upsert one row per learner)."""
    import json as _json
    payload = {k: v for k, v in state.items() if k != "_persisted_at"}
    conn = get_db()
    conn.execute("""
        INSERT INTO learner_state (learner_id, state_json, updated_at)
        VALUES (?, ?, datetime('now'))
        ON CONFLICT(learner_id) DO UPDATE SET
            state_json = excluded.state_json,
            updated_at = datetime('now')
    """, (learner_id, _json.dumps(payload, ensure_ascii=False)))
    conn.commit()
    conn.close()


def read_retention_state(learner_id: str = "default") -> dict | None:
    """Return the persisted retention row (streak/freeze/goal), or None if absent."""
    import json as _json
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM retention_state WHERE learner_id = ?", (learner_id,),
    ).fetchone()
    conn.close()
    if not row:
        return None
    state = dict(row)
    try:
        state["milestones"] = _json.loads(state.pop("milestones_json") or "[]")
    except (ValueError, TypeError):
        state["milestones"] = []
    try:
        state["today_event"] = _json.loads(state.pop("today_event_json") or "{}")
    except (ValueError, TypeError):
        state["today_event"] = {}
    return state


def write_retention_state(state: dict, learner_id: str = "default") -> None:
    """Upsert the retention row. Accepts the dict shape returned by
    read_retention_state (with `milestones`/`today_event` as objects)."""
    import json as _json
    conn = get_db()
    conn.execute("""
        INSERT INTO retention_state
            (learner_id, streak_count, longest_streak, last_active_date,
             freezes_available, freezes_earned_total, last_freeze_date,
             milestones_json, daily_goal, today_event_json, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
        ON CONFLICT(learner_id) DO UPDATE SET
            streak_count = excluded.streak_count,
            longest_streak = excluded.longest_streak,
            last_active_date = excluded.last_active_date,
            freezes_available = excluded.freezes_available,
            freezes_earned_total = excluded.freezes_earned_total,
            last_freeze_date = excluded.last_freeze_date,
            milestones_json = excluded.milestones_json,
            daily_goal = excluded.daily_goal,
            today_event_json = excluded.today_event_json,
            updated_at = datetime('now')
    """, (
        learner_id,
        int(state.get("streak_count") or 0),
        int(state.get("longest_streak") or 0),
        state.get("last_active_date"),
        int(state.get("freezes_available") or 0),
        int(state.get("freezes_earned_total") or 0),
        state.get("last_freeze_date"),
        _json.dumps(state.get("milestones") or [], ensure_ascii=False),
        str(state.get("daily_goal") or "clear_due"),
        _json.dumps(state.get("today_event") or {}, ensure_ascii=False),
    ))
    conn.commit()
    conn.close()


def mastery_pool_stats(level: str = "A1", pass_score: float = 75.0,
                       required: int = 50) -> dict:
    """Deterministic 50-example mastery pool (Mastery Engine Â§8), computed from
    concept_progress. Breadth is de-duplicated by concept: each distinct concept
    with a passing mastery score counts once toward `accumulated`."""
    conn = get_db()
    rows = conn.execute(
        "SELECT concept_tag, mastery_score FROM concept_progress WHERE level = ? AND mastery_score >= ?",
        (level, pass_score),
    ).fetchall()
    conn.close()
    scores = [float(r["mastery_score"] or 0) for r in rows]
    accumulated = len(scores)
    average = round(sum(scores) / accumulated, 1) if scores else 0.0
    return {
        "milestone": level,
        "required_examples": required,
        "accumulated": min(accumulated, required),
        "raw_accumulated": accumulated,
        "average_score": average,
        "complete": accumulated >= required and average >= 85.0,
    }


def _practice_row_to_dict(row):
    item = dict(row)
    try:
        item["lesson"] = json.loads(item.pop("lesson_json") or "{}")
    except json.JSONDecodeError:
        item["lesson"] = {}
    item["completed"] = bool(item.get("completed"))
    return item


def save_generated_practice(lesson: dict, request: str, category: str = "mixed",
                            skill: str = "mixed", difficulty: str = "beginner") -> dict:
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        INSERT INTO generated_practices
        (title, request, category, skill, difficulty, estimated_minutes, lesson_json, source)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        lesson.get("title") or "Generated Greek Practice",
        request,
        category,
        skill,
        difficulty,
        int(lesson.get("estimated_minutes") or 15),
        json.dumps(lesson, ensure_ascii=False),
        lesson.get("source") or "fallback",
    ))
    practice_id = c.lastrowid
    conn.commit()

    c.execute("SELECT * FROM generated_practices WHERE id = ?", (practice_id,))
    row = c.fetchone()
    conn.close()
    return _practice_row_to_dict(row)


def list_generated_practices(limit: int = 20) -> list:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT * FROM generated_practices
        ORDER BY created_at DESC, id DESC
        LIMIT ?
    """, (limit,))
    rows = [_practice_row_to_dict(row) for row in c.fetchall()]
    conn.close()
    return rows


def get_generated_practice(practice_id: int) -> dict | None:
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM generated_practices WHERE id = ?", (practice_id,))
    row = c.fetchone()
    conn.close()
    return _practice_row_to_dict(row) if row else None


def complete_generated_practice(practice_id: int) -> dict | None:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        UPDATE generated_practices
        SET completed = 1, completed_at = datetime('now'), updated_at = datetime('now')
        WHERE id = ?
    """, (practice_id,))
    conn.commit()
    c.execute("SELECT * FROM generated_practices WHERE id = ?", (practice_id,))
    row = c.fetchone()
    conn.close()
    return _practice_row_to_dict(row) if row else None


def record_practice(word: str, word_ipa: str, user_phonemes: list,
                    reference_phonemes: list, score: float, errors: list,
                    feedback: str, category: str = "general"):
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO practice_sessions
        (word, word_ipa, user_phonemes, reference_phonemes, score, errors, feedback, category)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        word, word_ipa,
        json.dumps(user_phonemes),
        json.dumps(reference_phonemes),
        score,
        json.dumps(errors),
        feedback,
        category
    ))

    # Update daily stats
    today = date.today().isoformat()
    c.execute("""
        INSERT INTO daily_stats (date, words_practiced, avg_score)
        VALUES (?, 1, ?)
        ON CONFLICT(date) DO UPDATE SET
            words_practiced = words_practiced + 1,
            avg_score = (avg_score * words_practiced + ?) / (words_practiced + 1)
    """, (today, score, score))

    conn.commit()
    conn.close()


def update_vocab_progress(word: str, category: str, score: float):
    """FSRS-based spaced repetition. Replaces the old SM-2 algorithm."""
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM vocabulary_progress WHERE word = ?", (word,))
    row = c.fetchone()
    review = _fsrs_review(row, score)

    c.execute("""
        INSERT INTO vocabulary_progress
        (word, category, stability, difficulty, state, step, last_review_at, lapses,
         next_review, last_score, total_attempts)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
        ON CONFLICT(word) DO UPDATE SET
            stability = ?,
            difficulty = ?,
            state = ?,
            step = ?,
            last_review_at = ?,
            lapses = ?,
            next_review = ?,
            last_score = ?,
            total_attempts = total_attempts + 1,
            updated_at = datetime('now')
    """, (
        word, category, review["stability"], review["difficulty"], review["state"], review["step"],
        review["last_review_at"], review["lapses"], review["next_review"], review["last_score"],
        review["stability"], review["difficulty"], review["state"], review["step"],
        review["last_review_at"], review["lapses"], review["next_review"], review["last_score"],
    ))

    conn.commit()
    conn.close()


def update_concept_mastery(concept_tag: str, dimension: str, score: float, *,
                           is_production: bool = False) -> dict:
    """Update the FSRS state for one concept/dimension card."""
    concept_tag = str(concept_tag or "").strip()[:160]
    dimension = _dimension_key(dimension)[:40]
    if not concept_tag:
        raise ValueError("concept_tag is required")
    if not dimension:
        raise ValueError("dimension is required")

    score = max(0.0, min(100.0, float(score or 0)))
    conn = get_db()
    c = conn.cursor()
    if dimension not in _MASTERY_DIMENSIONS:
        dimension = "vocabulary"
    table_name = f"mastery_{dimension}"
    row = c.execute(
        f"SELECT * FROM {table_name} WHERE concept_tag = ?",
        (concept_tag,),
    ).fetchone()
    state_before = _fsrs_state_snapshot(row)
    review = _fsrs_review(row, score)
    attempts = int(_row_get(row, "attempts", 0) or 0) + 1
    production_attempts = int(_row_get(row, "production_attempts", 0) or 0) + (1 if is_production else 0)

    c.execute(f"""
        INSERT INTO {table_name}
        (concept_tag, stability, difficulty, state, step,
         last_review_at, lapses, next_review, attempts, production_attempts,
         last_score, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
        ON CONFLICT(concept_tag) DO UPDATE SET
            stability = excluded.stability,
            difficulty = excluded.difficulty,
            state = excluded.state,
            step = excluded.step,
            last_review_at = excluded.last_review_at,
            lapses = excluded.lapses,
            next_review = excluded.next_review,
            attempts = excluded.attempts,
            production_attempts = excluded.production_attempts,
            last_score = excluded.last_score,
            updated_at = datetime('now')
    """, (
        concept_tag, review["stability"], review["difficulty"], review["state"],
        review["step"], review["last_review_at"], review["lapses"], review["next_review"],
        attempts, production_attempts, score,
    ))
    conn.commit()
    after_row = c.execute(
        f"SELECT * FROM {table_name} WHERE concept_tag = ?",
        (concept_tag,),
    ).fetchone()
    state_after = _fsrs_state_snapshot(after_row)
    conn.close()
    return {
        "concept_tag": concept_tag,
        "dimension": dimension,
        "score": score,
        "state_before": state_before,
        "state_after": state_after,
    }


def get_concept_mastery(concept_tag: str) -> dict[str, dict]:
    concept_tag = str(concept_tag or "")[:160]
    conn = get_db()
    out = {}
    for dimension in _MASTERY_DIMENSIONS:
        row = conn.execute(
            f"SELECT * FROM mastery_{dimension} WHERE concept_tag = ?",
            (concept_tag,),
        ).fetchone()
        if row:
            item = dict(row)
            item["dimension"] = dimension
            out[dimension] = item
    conn.close()
    return out


def avg_stability(dimension: str) -> float:
    dimension = _dimension_key(dimension)
    if dimension not in _MASTERY_DIMENSIONS:
        dimension = "vocabulary"
    conn = get_db()
    row = conn.execute(
        f"SELECT AVG(stability) AS avg_stability FROM mastery_{dimension}",
    ).fetchone()
    conn.close()
    return float(row["avg_stability"] or 0.0) if row else 0.0


def list_concept_mastery_rows() -> list[dict]:
    """Return all per-dimension concept mastery rows with a dimension field."""
    conn = get_db()
    rows: list[dict] = []
    for dimension in _MASTERY_DIMENSIONS:
        fetched = conn.execute(f"SELECT * FROM mastery_{dimension}").fetchall()
        for row in fetched:
            item = dict(row)
            item["dimension"] = dimension
            rows.append(item)
    conn.close()
    return rows


def get_due_words():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT * FROM vocabulary_progress
        WHERE date(substr(next_review, 1, 10)) <= date('now')
        ORDER BY next_review ASC
    """)
    rows = [dict(row) for row in c.fetchall()]
    conn.close()
    return rows


def get_progress_stats():
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) as total FROM practice_sessions")
    total_sessions = c.fetchone()["total"]

    c.execute("SELECT AVG(score) as avg FROM practice_sessions")
    avg_score = c.fetchone()["avg"] or 0

    c.execute("""
        SELECT date, words_practiced, avg_score
        FROM daily_stats
        ORDER BY date DESC
        LIMIT 30
    """)
    daily = [dict(row) for row in c.fetchall()]

    c.execute("""
        SELECT category, COUNT(*) as count, AVG(score) as avg_score
        FROM practice_sessions
        GROUP BY category
    """)
    by_category = [dict(row) for row in c.fetchall()]

    c.execute("""
        SELECT word, AVG(score) as avg_score, COUNT(*) as attempts
        FROM practice_sessions
        GROUP BY word
        ORDER BY avg_score ASC
        LIMIT 10
    """)
    weakest = [dict(row) for row in c.fetchall()]

    c.execute("""
        SELECT user_phonemes, reference_phonemes, errors
        FROM practice_sessions
        ORDER BY created_at DESC
        LIMIT 100
    """)
    phoneme_errors = {}
    for row in c.fetchall():
        errors = json.loads(row["errors"] or "[]")
        for e in errors:
            key = f"{e.get('produced','?')}\u2192{e.get('expected','?')}"
            phoneme_errors[key] = phoneme_errors.get(key, 0) + 1

    top_errors = sorted(phoneme_errors.items(), key=lambda x: x[1], reverse=True)[:10]

    c.execute("""
        SELECT COUNT(DISTINCT date) as streak
        FROM daily_stats
        WHERE date >= date('now', '-30 days')
    """)
    streak = c.fetchone()["streak"]

    conn.close()
    return {
        "total_sessions": total_sessions,
        "avg_score": round(avg_score, 1),
        "daily_history": daily,
        "by_category": by_category,
        "weakest_words": weakest,
        "top_phoneme_errors": [{"pattern": k, "count": v} for k, v in top_errors],
        "streak_days": streak,
    }


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# Home greeting questions
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def save_home_question(question: str, question_en: str = "", category: str = "general") -> dict:
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO home_questions (question, question_en, category) VALUES (?, ?, ?)",
        (question, question_en, category),
    )
    qid = c.lastrowid
    conn.commit()
    c.execute("SELECT * FROM home_questions WHERE id = ?", (qid,))
    row = c.fetchone()
    conn.close()
    return dict(row)


def list_home_questions(limit: int = 20) -> list:
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "SELECT * FROM home_questions ORDER BY asked_at DESC, id DESC LIMIT ?",
        (limit,),
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def answer_home_question(question_id: int, answer: str) -> dict | None:
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "UPDATE home_questions SET answer = ?, answered_at = datetime('now') WHERE id = ?",
        (answer, question_id),
    )
    conn.commit()
    c.execute("SELECT * FROM home_questions WHERE id = ?", (question_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# Generated items (adaptive words + generated sentences)
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def save_generated_item(kind: str, greek: str, english: str = "", ipa: str = "",
                        transliteration: str = "", sentence: str = "",
                        category: str = "general", difficulty: str = "beginner",
                        source: str = "fallback") -> dict:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO generated_items
        (kind, category, greek, english, ipa, transliteration, sentence, difficulty, source)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (kind, category, greek, english, ipa, transliteration, sentence, difficulty, source))
    item_id = c.lastrowid
    conn.commit()
    c.execute("SELECT * FROM generated_items WHERE id = ?", (item_id,))
    row = c.fetchone()
    conn.close()
    return dict(row)


def list_generated_items(kind: str | None = None, category: str | None = None,
                         limit: int = 50) -> list:
    conn = get_db()
    c = conn.cursor()
    query = "SELECT * FROM generated_items"
    clauses, params = [], []
    if kind:
        clauses.append("kind = ?")
        params.append(kind)
    if category and category != "mixed":
        clauses.append("category = ?")
        params.append(category)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY created_at DESC, id DESC LIMIT ?"
    params.append(limit)
    c.execute(query, params)
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def bump_generated_item(item_id: int, score: float) -> None:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        UPDATE generated_items
        SET times_practiced = times_practiced + 1,
            best_score = MAX(best_score, ?)
        WHERE id = ?
    """, (score, item_id))
    conn.commit()
    conn.close()


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# Conversation scenarios
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def save_scenario(title: str, description: str = "", level: str = "A1",
                  category: str = "general", persona: str = "Eleni",
                  opening_line_el: str = "", opening_line_en: str = "",
                  source: str = "fallback") -> dict:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO scenarios
        (title, description, level, category, persona, opening_line_el, opening_line_en, source)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (title, description, level, category, persona, opening_line_el, opening_line_en, source))
    sid = c.lastrowid
    conn.commit()
    c.execute("SELECT * FROM scenarios WHERE id = ?", (sid,))
    row = c.fetchone()
    conn.close()
    return _scenario_row(row)


def list_scenarios(limit: int = 30) -> list:
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM scenarios ORDER BY created_at DESC, id DESC LIMIT ?", (limit,))
    rows = [_scenario_row(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_scenario(scenario_id: int) -> dict | None:
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM scenarios WHERE id = ?", (scenario_id,))
    row = c.fetchone()
    conn.close()
    return _scenario_row(row) if row else None


def mark_scenario_chosen(scenario_id: int) -> None:
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE scenarios SET chosen_count = chosen_count + 1 WHERE id = ?", (scenario_id,))
    conn.commit()
    conn.close()


def mark_scenario_completed(scenario_id: int) -> None:
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE scenarios SET completed = 1 WHERE id = ?", (scenario_id,))
    conn.commit()
    conn.close()


def _scenario_row(row) -> dict:
    item = dict(row)
    item["completed"] = bool(item.get("completed"))
    return item


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# Conversations + turns
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def create_conversation(scenario_id: int | None, scenario_title: str,
                        persona: str = "Eleni", mode: str = "scenario") -> dict:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO conversations (scenario_id, scenario_title, persona, mode)
        VALUES (?, ?, ?, ?)
    """, (scenario_id, scenario_title, persona, mode))
    cid = c.lastrowid
    conn.commit()
    conn.close()
    return get_conversation(cid)


def add_turn(conversation_id: int, role: str, text_el: str = "", text_en: str = "",
             heard: str = "", pron_score: float | None = None,
             errors: list | None = None, audio_path: str | None = None) -> dict:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO conversation_turns
        (conversation_id, role, text_el, text_en, heard, pron_score, errors_json, audio_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        conversation_id, role, text_el, text_en, heard, pron_score,
        json.dumps(errors or [], ensure_ascii=False), audio_path,
    ))
    tid = c.lastrowid
    conn.commit()
    c.execute("SELECT * FROM conversation_turns WHERE id = ?", (tid,))
    row = c.fetchone()
    conn.close()
    return _turn_row(row)


def update_turn_audio(turn_id: int, audio_path: str) -> None:
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE conversation_turns SET audio_path = ? WHERE id = ?", (audio_path, turn_id))
    conn.commit()
    conn.close()


def update_turn_scoring(turn_id: int, pron_score: float | None, errors: list | None) -> None:
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "UPDATE conversation_turns SET pron_score = ?, errors_json = ? WHERE id = ?",
        (pron_score, json.dumps(errors or [], ensure_ascii=False), turn_id),
    )
    conn.commit()
    conn.close()


def finish_conversation(conversation_id: int, overall_score: float, report: dict) -> dict | None:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        UPDATE conversations
        SET status = 'finished', overall_score = ?, report_json = ?, ended_at = datetime('now')
        WHERE id = ?
    """, (overall_score, json.dumps(report, ensure_ascii=False), conversation_id))
    conn.commit()
    conn.close()
    return get_conversation(conversation_id)


def get_conversation(conversation_id: int) -> dict | None:
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM conversations WHERE id = ?", (conversation_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        return None
    convo = dict(row)
    try:
        convo["report"] = json.loads(convo.pop("report_json") or "null")
    except json.JSONDecodeError:
        convo["report"] = None
    c.execute(
        "SELECT * FROM conversation_turns WHERE conversation_id = ? ORDER BY id ASC",
        (conversation_id,),
    )
    convo["turns"] = [_turn_row(r) for r in c.fetchall()]
    conn.close()
    return convo


def list_conversations(limit: int = 20) -> list:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT id, scenario_title, persona, status, overall_score, started_at, ended_at
        FROM conversations
        ORDER BY started_at DESC, id DESC
        LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def _turn_row(row) -> dict:
    item = dict(row)
    try:
        item["errors"] = json.loads(item.pop("errors_json") or "[]")
    except json.JSONDecodeError:
        item["errors"] = []
    return item


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# Media studio (songs + video transcripts)
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def _media_row(row) -> dict:
    item = dict(row)
    try:
        item["analysis"] = json.loads(item.pop("analysis_json") or "{}")
    except json.JSONDecodeError:
        item["analysis"] = {}
    return item


def _media_lesson_row(row) -> dict:
    item = dict(row)
    try:
        item["payload"] = json.loads(item.pop("payload_json") or "{}")
    except json.JSONDecodeError:
        item["payload"] = {}
    try:
        item["report"] = json.loads(item.pop("report_json", "{}") or "{}")
    except json.JSONDecodeError:
        item["report"] = {}
    return item


def save_media_item(kind: str, title: str, analysis: dict, raw_text: str = "",
                    artist: str = "", source_url: str = "", level: str = "A1",
                    source: str = "fallback", lessons: list | None = None) -> dict:
    """Persist a pasted song/video plus its analysis and ordered lesson plan."""
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO media_items
        (kind, title, artist, source_url, raw_text, analysis_json, level, source, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'ready')
    """, (
        kind, title, artist, source_url, raw_text,
        json.dumps(analysis, ensure_ascii=False), level, source,
    ))
    media_id = c.lastrowid

    for idx, lesson in enumerate(lessons or []):
        c.execute("""
            INSERT INTO media_lessons (media_id, idx, kind, title, payload_json, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            media_id, idx,
            str(lesson.get("kind") or "vocab"),
            str(lesson.get("title") or f"Step {idx + 1}"),
            json.dumps(lesson.get("payload") or lesson, ensure_ascii=False),
            "available" if idx == 0 else "locked",
        ))

    conn.commit()
    conn.close()
    return get_media_item(media_id)


def list_media_items(kind: str | None = None, limit: int = 50) -> list:
    conn = get_db()
    c = conn.cursor()
    if kind:
        c.execute(
            "SELECT * FROM media_items WHERE kind = ? ORDER BY created_at DESC, id DESC LIMIT ?",
            (kind, limit),
        )
    else:
        c.execute("SELECT * FROM media_items ORDER BY created_at DESC, id DESC LIMIT ?", (limit,))
    rows = [_media_row(r) for r in c.fetchall()]
    # Attach a compact lesson progress summary for list cards.
    for item in rows:
        cur = c.execute(
            "SELECT COUNT(*) total, SUM(CASE WHEN status='done' THEN 1 ELSE 0 END) done "
            "FROM media_lessons WHERE media_id = ?",
            (item["id"],),
        ).fetchone()
        item["lesson_total"] = cur["total"] or 0
        item["lesson_done"] = cur["done"] or 0
    conn.close()
    return rows


def get_media_item(media_id: int) -> dict | None:
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM media_items WHERE id = ?", (media_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        return None
    item = _media_row(row)
    c.execute("SELECT * FROM media_lessons WHERE media_id = ? ORDER BY idx ASC", (media_id,))
    item["lessons"] = [_media_lesson_row(r) for r in c.fetchall()]
    item["lesson_total"] = len(item["lessons"])
    item["lesson_done"] = sum(1 for l in item["lessons"] if l["status"] == "done")
    conn.close()
    return item


def get_media_lesson(lesson_id: int) -> dict | None:
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM media_lessons WHERE id = ?", (lesson_id,))
    row = c.fetchone()
    conn.close()
    return _media_lesson_row(row) if row else None


def update_media_lesson_payload(lesson_id: int, payload: dict) -> dict | None:
    """Persist generated content (e.g. interactive exercises) back into a lesson."""
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "UPDATE media_lessons SET payload_json = ? WHERE id = ?",
        (json.dumps(payload, ensure_ascii=False), lesson_id),
    )
    conn.commit()
    c.execute("SELECT * FROM media_lessons WHERE id = ?", (lesson_id,))
    row = c.fetchone()
    conn.close()
    return _media_lesson_row(row) if row else None


def complete_media_lesson(lesson_id: int, score: float, report: dict | None = None) -> dict | None:
    """Mark a lesson done, unlock the next one, and report what changed."""
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM media_lessons WHERE id = ?", (lesson_id,))
    row = c.fetchone()
    if not row:
        conn.close()
        return None
    lesson = _media_lesson_row(row)
    media_id = lesson["media_id"]

    c.execute(
        "UPDATE media_lessons SET status = 'done', score = ?, report_json = ?, completed_at = datetime('now') WHERE id = ?",
        (score, json.dumps(report or {}, ensure_ascii=False), lesson_id),
    )
    # Unlock the next locked lesson in sequence.
    nxt = c.execute(
        "SELECT id FROM media_lessons WHERE media_id = ? AND idx > ? AND status = 'locked' ORDER BY idx ASC LIMIT 1",
        (media_id, lesson["idx"]),
    ).fetchone()
    next_unlocked = None
    if nxt:
        c.execute("UPDATE media_lessons SET status = 'available' WHERE id = ?", (nxt["id"],))
        next_unlocked = nxt["id"]

    done = c.execute(
        "SELECT COUNT(*) total, SUM(CASE WHEN status='done' THEN 1 ELSE 0 END) done "
        "FROM media_lessons WHERE media_id = ?",
        (media_id,),
    ).fetchone()
    conn.commit()
    conn.close()
    return {
        "lesson_id": lesson_id,
        "media_id": media_id,
        "kind": lesson["kind"],
        "title": lesson["title"],
        "score": score,
        "next_unlocked": next_unlocked,
        "lesson_total": done["total"] or 0,
        "lesson_done": done["done"] or 0,
        "media_complete": (done["done"] or 0) >= (done["total"] or 0),
    }


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# Learn Path nodes
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def get_learn_node(node_key: str) -> dict | None:
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM learn_nodes WHERE node_key = ?", (node_key,))
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    item = dict(row)
    try:
        item["exercises"] = json.loads(item.pop("exercises_json") or "null")
    except json.JSONDecodeError:
        item["exercises"] = None
    try:
        item["report"] = json.loads(item.pop("report_json", "{}") or "{}")
    except json.JSONDecodeError:
        item["report"] = {}
    return item


def list_learn_nodes() -> dict:
    """Return {node_key: {status, score}} for every node the learner has touched."""
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT node_key, status, score FROM learn_nodes")
    out = {r["node_key"]: {"status": r["status"], "score": r["score"]} for r in c.fetchall()}
    conn.close()
    return out


def save_learn_node_exercises(node_key: str, unit_id: str, kind: str, caption: str,
                              exercises: list, source: str = "fallback",
                              lesson_shape: str = "new_concept", shape_reason: str = "") -> None:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO learn_nodes
            (node_key, unit_id, kind, caption, exercises_json, source, status, lesson_shape, shape_reason)
        VALUES (?, ?, ?, ?, ?, ?, 'available', ?, ?)
        ON CONFLICT(node_key) DO UPDATE SET
            unit_id = excluded.unit_id,
            kind = excluded.kind,
            caption = excluded.caption,
            exercises_json = excluded.exercises_json,
            source = excluded.source,
            lesson_shape = excluded.lesson_shape,
            shape_reason = excluded.shape_reason,
            updated_at = datetime('now')
    """, (node_key, unit_id, kind, caption, json.dumps(exercises, ensure_ascii=False),
          source, lesson_shape, shape_reason))
    conn.commit()
    conn.close()


def record_exercise_attempts(rows: list[dict], *, source: str = "learn", node_key: str = "",
                             unit_id: str = "", concept_tag: str = "") -> int:
    """Persist per-exercise evidence rows. Each row carries the learner's raw
    answer + the server-graded result. Defaults fill in shared context. Returns
    the number of rows written."""
    rows = [r for r in (rows or []) if isinstance(r, dict)]
    if not rows:
        return 0
    conn = get_db()
    c = conn.cursor()
    for r in rows:
        c.execute("""
            INSERT INTO exercise_attempts
            (source, node_key, unit_id, concept_tag, exercise_type, greek, prompt,
             user_answer, correct_answer, score, correct, scoring_target,
             mastery_dimension, counts_for_mastery)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(r.get("source") or source)[:20],
            str(r.get("node_key") or node_key)[:120],
            str(r.get("unit_id") or unit_id)[:60],
            str(r.get("concept_tag") or concept_tag)[:160],
            str(r.get("exercise_type") or r.get("type") or "")[:40],
            str(r.get("greek") or "")[:300],
            str(r.get("prompt") or "")[:400],
            str(r.get("user_answer") or "")[:400],
            str(r.get("correct_answer") or r.get("answer") or "")[:400],
            float(r.get("score") or 0),
            1 if r.get("correct") else 0,
            str(r.get("scoring_target") or "")[:40],
            str(r.get("mastery_dimension") or "")[:40],
            0 if r.get("counts_for_mastery") is False else 1,
        ))
    n = len(rows)
    conn.commit()
    conn.close()
    return n


def list_exercise_attempts(node_key: str | None = None, limit: int = 200) -> list[dict]:
    conn = get_db()
    c = conn.cursor()
    if node_key:
        rows = c.execute(
            "SELECT * FROM exercise_attempts WHERE node_key = ? ORDER BY id DESC LIMIT ?",
            (node_key, limit),
        ).fetchall()
    else:
        rows = c.execute(
            "SELECT * FROM exercise_attempts ORDER BY id DESC LIMIT ?", (limit,),
        ).fetchall()
    out = [dict(r) for r in rows]
    conn.close()
    return out


def weak_words_from_attempts(limit: int = 20, threshold: float = 60.0) -> list[dict]:
    """Greek words whose average graded score is below `threshold` â€” the durable,
    evidence-backed input to weak-word targeting and repair lessons."""
    conn = get_db()
    c = conn.cursor()
    rows = c.execute("""
        SELECT greek, AVG(score) AS avg_s, COUNT(*) AS n
        FROM exercise_attempts
        WHERE greek != '' AND counts_for_mastery = 1
        GROUP BY greek HAVING avg_s < ? ORDER BY avg_s ASC LIMIT ?
    """, (threshold, limit)).fetchall()
    out = [{"greek": r["greek"], "avg_score": round(r["avg_s"], 1), "attempts": r["n"]} for r in rows]
    conn.close()
    return out


def record_served_item(*, fingerprint: str, user_id: str = "local", concept_tag: str = "",
                       dimension: str = "", exercise_type: str = "",
                       lesson_id: str = "", outcome: str = "served") -> int:
    """Record that an item fingerprint was served. Returns the inserted row id."""
    fp = str(fingerprint or "").strip()
    if not fp:
        return 0
    conn = get_db()
    try:
        c = conn.cursor()
        c.execute("""
            INSERT INTO served_items
                (user_id, fingerprint, concept_tag, dimension, exercise_type, lesson_id, outcome)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            str(user_id or "local")[:80],
            fp[:80],
            str(concept_tag or "")[:160],
            str(dimension or "")[:40],
            str(exercise_type or "")[:40],
            str(lesson_id or "")[:160],
            str(outcome or "served")[:40],
        ))
        row_id = c.lastrowid
        conn.commit()
        return row_id
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def record_served_items(rows: list[dict], *, user_id: str = "local",
                        lesson_id: str = "", outcome: str = "served") -> int:
    rows = [r for r in (rows or []) if isinstance(r, dict) and r.get("fingerprint")]
    if not rows:
        return 0
    conn = get_db()
    try:
        c = conn.cursor()
        for r in rows:
            c.execute("""
                INSERT INTO served_items
                    (user_id, fingerprint, concept_tag, dimension, exercise_type, lesson_id, outcome)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                str(r.get("user_id") or user_id or "local")[:80],
                str(r.get("fingerprint") or "")[:80],
                str(r.get("concept_tag") or "")[:160],
                str(r.get("dimension") or "")[:40],
                str(r.get("exercise_type") or r.get("type") or "")[:40],
                str(r.get("lesson_id") or lesson_id or "")[:160],
                str(r.get("outcome") or outcome or "served")[:40],
            ))
        n = len(rows)
        conn.commit()
        return n
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def fingerprint_seen_elsewhere(fingerprint: str, lesson_id: str = "",
                               user_id: str = "local") -> bool:
    fp = str(fingerprint or "").strip()
    if not fp:
        return False
    conn = get_db()
    c = conn.cursor()
    row = c.execute("""
        SELECT 1 FROM served_items
        WHERE user_id = ? AND fingerprint = ? AND COALESCE(lesson_id, '') != ?
        LIMIT 1
    """, (str(user_id or "local")[:80], fp[:80], str(lesson_id or "")[:160])).fetchone()
    conn.close()
    return row is not None


def list_served_items(limit: int = 200) -> list[dict]:
    conn = get_db()
    c = conn.cursor()
    rows = c.execute(
        "SELECT * FROM served_items ORDER BY id DESC LIMIT ?",
        (int(limit or 200),),
    ).fetchall()
    out = [dict(r) for r in rows]
    conn.close()
    return out


def complete_learn_node(node_key: str, score: float, unit_id: str = "", kind: str = "",
                        caption: str = "", report: dict | None = None,
                        status: str = "completed") -> dict:
    """Record a Learn Path node result. `status` is 'completed' (passed the
    mastery gate â†’ unlocks the next node) or 'attempted' (evidence recorded, node
    stays replayable). A node that already passed is never downgraded by a weaker
    retry."""
    final_status = "completed" if status == "completed" else "attempted"
    report_json = json.dumps(report or {}, ensure_ascii=False)
    conn = get_db()
    c = conn.cursor()
    existing = c.execute("SELECT status FROM learn_nodes WHERE node_key = ?", (node_key,)).fetchone()
    if existing and existing["status"] == "completed":
        final_status = "completed"   # never un-complete a passed node
    if existing:
        c.execute("""
            UPDATE learn_nodes SET
                status = ?,
                score = ?,
                report_json = ?,
                unit_id = CASE WHEN ? != '' THEN ? ELSE unit_id END,
                kind = CASE WHEN ? != '' THEN ? ELSE kind END,
                caption = CASE WHEN ? != '' THEN ? ELSE caption END,
                completed_at = CASE WHEN ? = 'completed' THEN datetime('now') ELSE completed_at END,
                updated_at = datetime('now')
            WHERE node_key = ?
        """, (final_status, score, report_json, unit_id, unit_id, kind, kind,
              caption, caption, final_status, node_key))
    else:
        c.execute("""
            INSERT INTO learn_nodes (node_key, unit_id, kind, caption, status, score,
                                     report_json, completed_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?,
                    CASE WHEN ? = 'completed' THEN datetime('now') ELSE NULL END, datetime('now'))
        """, (node_key, unit_id, kind, caption, final_status, score, report_json, final_status))
    conn.commit()
    conn.close()
    return {"node_key": node_key, "status": final_status, "score": score}


def delete_media_item(media_id: int) -> bool:
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM media_lessons WHERE media_id = ?", (media_id,))
    c.execute("DELETE FROM media_items WHERE id = ?", (media_id,))
    deleted = c.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# Mistakes â€” canonical error store
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def record_mistake(user_id: str, attempt_id: int | None, concept_tag: str,
                   dimension: str, error_type: str, expected_form: str = "",
                   actual_form: str = "", phoneme: str = "", severity: float = 0.5) -> int:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO mistakes
        (user_id, attempt_id, concept_tag, dimension, error_type,
         expected_form, actual_form, phoneme, severity)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (str(user_id)[:40], attempt_id, str(concept_tag)[:160], str(dimension)[:40],
          str(error_type)[:40], str(expected_form)[:200], str(actual_form)[:200],
          str(phoneme)[:20], float(severity)))
    mid = c.lastrowid
    conn.commit()
    conn.close()
    return mid


def unresolved_mistakes(limit: int = 30) -> list[dict]:
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM mistakes WHERE resolved = 0 ORDER BY severity DESC, created_at DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def mistakes_by_concept(concept_tag: str, limit: int = 20) -> list[dict]:
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM mistakes WHERE concept_tag = ? AND resolved = 0 ORDER BY created_at DESC LIMIT ?",
        (str(concept_tag)[:160], limit),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def resolve_mistakes(mistake_ids: list[int]) -> int:
    if not mistake_ids:
        return 0
    conn = get_db()
    c = conn.cursor()
    placeholders = ",".join("?" for _ in mistake_ids)
    c.execute(
        f"UPDATE mistakes SET resolved = 1, resolved_at = datetime('now') WHERE id IN ({placeholders})",
        mistake_ids,
    )
    n = c.rowcount
    conn.commit()
    conn.close()
    return n


# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# Session context â€” last-session signal
# â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def save_session_context(practiced_concepts: list[str], dimensions: dict,
                         length_seconds: int = 0, greeting_state: str = "") -> int:
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO session_context
        (practiced_concepts_json, dimensions_json, length_seconds, greeting_state)
        VALUES (?, ?, ?, ?)
    """, (
        json.dumps(practiced_concepts or [], ensure_ascii=False),
        json.dumps(dimensions or {}, ensure_ascii=False),
        length_seconds,
        str(greeting_state)[:40],
    ))
    sid = c.lastrowid
    conn.commit()
    conn.close()
    return sid


def last_session_context() -> dict | None:
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM session_context ORDER BY id DESC LIMIT 1",
    ).fetchone()
    conn.close()
    if not row:
        return None
    item = dict(row)
    try:
        item["practiced_concepts"] = json.loads(item.pop("practiced_concepts_json") or "[]")
    except (json.JSONDecodeError, TypeError):
        item["practiced_concepts"] = []
    try:
        item["dimensions"] = json.loads(item.pop("dimensions_json") or "{}")
    except (json.JSONDecodeError, TypeError):
        item["dimensions"] = {}
    return item
