import os
import json
import hashlib
import re
import shutil
import tempfile
import subprocess
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException, Body, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse
from starlette.concurrency import run_in_threadpool
import io

from config import settings
from database import (
    add_turn,
    answer_home_question,
    bump_generated_item,
    complete_generated_practice,
    complete_learn_node,
    complete_media_lesson,
    create_conversation,
    delete_media_item,
    get_learn_node,
    list_learn_nodes,
    save_learn_node_exercises,
    finish_conversation,
    get_conversation,
    get_generated_practice,
    get_due_words,
    get_media_item,
    get_media_lesson,
    get_progress_stats,
    get_scenario,
    init_db,
    list_conversations,
    list_generated_items,
    list_generated_practices,
    list_home_questions,
    list_media_items,
    list_scenarios,
    mark_scenario_chosen,
    mark_scenario_completed,
    record_exercise_attempts,
    record_mistake,
    record_practice,
    save_generated_item,
    save_generated_practice,
    save_home_question,
    save_media_item,
    save_scenario,
    update_media_lesson_payload,
    update_turn_audio,
    update_turn_scoring,
    update_vocab_progress,
)
from pipeline.curriculum_engine import (
    current_progress as curriculum_current_progress,
    current_recommendations as curriculum_current_recommendations,
    get_daily_plan as curriculum_daily_plan,
    record_attempt as curriculum_record_attempt,
    remediation as curriculum_remediation,
    section_detail as curriculum_section_detail,
    start_lesson as curriculum_start_lesson,
    start_level_check as curriculum_start_level_check,
    submit_level_check as curriculum_submit_level_check,
)

import unicodedata


def _strip_greek(text: str) -> str:
    """Lowercase and remove accents/punctuation for lenient text comparison."""
    text = unicodedata.normalize("NFD", (text or "").lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return "".join(c for c in text if c.isalnum() or c.isspace()).strip()


def _words_match(heard: str, target: str) -> bool:
    """True if the recognized text matches the target word/phrase (accent- and
    punctuation-insensitive). Substring match handles whisper adding stray words."""
    h, t = _strip_greek(heard), _strip_greek(target)
    if not h or not t:
        return False
    return t in h or h in t


def _prepare_clean_wav(audio_bytes: bytes, filename: str):
    """Write an upload to a temp file and convert to a clean 16 kHz mono WAV.

    The filter chain (highpass/lowpass → afftdn denoise → loudnorm) matters a lot
    for recognition quality on laptop mics. Returns (wav_path, cleanup_paths).
    """
    suffix = Path(filename or "rec.webm").suffix or ".webm"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tf:
        tf.write(audio_bytes)
        audio_path = tf.name

    if not audio_path.endswith(".wav"):
        wav_path = audio_path.replace(suffix, ".wav")
    else:
        wav_path = audio_path.replace(".wav", ".clean.wav")

    ffmpeg_ok = False
    try:
        proc = subprocess.run(
            [
                # Light touch only: a high-pass to drop rumble + loudnorm for a
                # consistent level. We deliberately DON'T denoise (afftdn) — it
                # smears quiet Greek onsets (e.g. "δεν") and hurts recognition.
                "ffmpeg", "-y", "-i", audio_path,
                "-af", "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11",
                "-ar", "16000", "-ac", "1",
                "-c:a", "pcm_s16le",
                wav_path,
            ],
            capture_output=True, timeout=30,
        )
        ffmpeg_ok = proc.returncode == 0 and os.path.exists(wav_path) and os.path.getsize(wav_path) > 44
    except Exception as exc:
        print(f"[audio] ffmpeg conversion failed: {exc}")

    if not ffmpeg_ok:
        wav_path = audio_path  # Best effort: let the recognizer try the raw file

    cleanup = [audio_path]
    if wav_path != audio_path:
        cleanup.append(wav_path)
    return wav_path, cleanup


def _clean_heard(text: str) -> str:
    """Collapse Whisper's runaway repetition and cap length for display/matching."""
    heard = (text or "").strip()
    heard = re.sub(r"(.)\1{4,}", r"\1\1", heard)
    heard = re.sub(r"(\b\w+\b)( \1){2,}", r"\1 \1", heard)
    if len(heard) > 120:
        heard = heard[:120].rstrip() + "…"
    return heard


CONV_AUDIO_DIR = Path(__file__).parent / "data" / "conv_audio"
# Persisted learner recordings from the Pronunciation Lab, so the lab can replay
# "what you said" and each attempt carries real spoken evidence. Served via
# GET /api/audio/attempts/{token}.
ATTEMPT_AUDIO_DIR = Path(__file__).parent / "data" / "attempt_audio"


def _transcribe_and_store(audio_bytes: bytes, filename: str, conversation_id: int,
                          language: str = "el", initial_prompt: str = ""):
    """Fast conversation path: transcribe a spoken turn and KEEP its cleaned WAV
    so pronunciation can be scored later at Finish. Returns (heard, wav_path)."""
    import uuid
    wav_path, cleanup = _prepare_clean_wav(audio_bytes, filename)
    keep = None
    try:
        from pipeline.transcriber import transcribe
        heard = _clean_heard((transcribe(
            wav_path, language=language, initial_prompt=initial_prompt, fast=True,
        ) or {}).get("transcript") or "")
        dest_dir = CONV_AUDIO_DIR / str(conversation_id)
        dest_dir.mkdir(parents=True, exist_ok=True)
        keep = dest_dir / f"{uuid.uuid4().hex}.wav"
        shutil.copyfile(wav_path, keep)
        return heard, str(keep)
    finally:
        for p in cleanup:
            try:
                os.unlink(p)
            except Exception:
                pass


def _score_wav_file(wav_path: str, heard: str, language: str = "el"):
    """Deep path: score a stored turn WAV against the eSpeak reference of what was
    heard. Returns (pron_score, errors)."""
    if not wav_path or not os.path.exists(wav_path) or not heard:
        return None, []
    from pipeline.phoneme_extractor import extract_phonemes
    from pipeline.reference import get_reference_phonemes
    from pipeline.scorer import score_pronunciation
    user_phonemes = extract_phonemes(wav_path)
    ref_phonemes = get_reference_phonemes(heard, language)
    if not user_phonemes or not ref_phonemes:
        return None, []
    scoring = score_pronunciation(user_phonemes, ref_phonemes)
    return scoring["overall_score"], scoring["errors"]


app = FastAPI(title="GreekΦωνή API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # Surface the TTS debug headers to the browser so the frontend can log which
    # provider spoke, the normalized-text hash, and the clip duration.
    expose_headers=[
        "X-TTS-Provider", "X-TTS-Text-Hash", "X-TTS-Duration", "X-TTS-Slow",
    ],
)

# Load curriculum data at startup
_curriculum = None


def get_curriculum():
    global _curriculum
    if _curriculum is None:
        with open(settings.data_path, "r", encoding="utf-8") as f:
            _curriculum = json.load(f)
    return _curriculum


def get_curriculum_safe():
    try:
        return get_curriculum()
    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "no_curriculum_files",
                "message": "Curriculum data file is missing.",
            },
        )
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "code": "curriculum_validation_failed",
                "message": f"Curriculum JSON could not be parsed: {exc.msg}",
            },
        )
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "progress_unavailable",
                "message": f"Curriculum progress is unavailable: {exc}",
            },
        )


@app.on_event("startup")
async def startup():
    init_db()
    _hydrate_learner_state()
    _warm_models_async()


def _hydrate_learner_state():
    """Load the precomputed Home snapshot into the in-memory singleton so reads
    are instant. Rebuilds once from the tables if missing/stale. Assumes a single
    uvicorn worker (the snapshot is a per-process singleton); with --reload the
    startup hook re-warms it automatically on every reload."""
    try:
        from pipeline import learner_state
        learner_state.hydrate(get_curriculum_safe_or_none())
        print("[learner_state] Home snapshot hydrated")
    except Exception as exc:
        print(f"[learner_state] hydration skipped (will rebuild lazily): {exc}")


def get_curriculum_safe_or_none():
    try:
        return get_curriculum()
    except Exception:
        return None


def _warm_models_async():
    """Load the heavy speech models in the background so the first real recording
    isn't a multi-second cold start."""
    import threading

    def _warm():
        try:
            import tempfile, wave, struct
            # 0.4s of silence at 16 kHz mono — enough to force model load.
            path = os.path.join(tempfile.gettempdir(), "_warm16k.wav")
            if not os.path.exists(path):
                with wave.open(path, "wb") as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
                    w.writeframes(struct.pack("<" + "h" * 6400, *([0] * 6400)))
            try:
                from pipeline.transcriber import transcribe
                transcribe(path, language="el", fast=True)
            except Exception as exc:
                print(f"[warmup] whisper warm skipped: {exc}")
            try:
                from pipeline.phoneme_extractor import extract_phonemes
                extract_phonemes(path)
            except Exception as exc:
                print(f"[warmup] wav2vec warm skipped: {exc}")
            print("[warmup] speech models ready")
        except Exception as exc:
            print(f"[warmup] failed: {exc}")

    threading.Thread(target=_warm, daemon=True).start()


# ──────────────────────────────────────────────
# Health & Status
# ──────────────────────────────────────────────

@app.get("/api/health")
async def health():
    from pipeline.llm_client import get_llm_status

    llm_status = get_llm_status()
    lm_available = (
        llm_status["available"]
        if llm_status.get("provider") == "lm_studio"
        else None
    )

    espeak_available = False
    try:
        r = subprocess.run(["espeak-ng", "--version"], capture_output=True, timeout=2)
        espeak_available = r.returncode == 0
    except Exception:
        pass

    tts_status = {"piper": {"available": False}, "kokoro": {"available": False}}
    try:
        from pipeline.speaker import get_tts_status
        tts_status = get_tts_status()
    except Exception:
        pass

    whisper_status = {
        "model": settings.whisper_model_size,
        "device": settings.whisper_device,
        "cpu_threads": settings.whisper_cpu_threads,
        "server_url": settings.whisper_server_url,
        "server_available": False,
    }
    if settings.whisper_server_url:
        try:
            import requests as req
            r = req.get(settings.whisper_server_url.rstrip("/") + "/health", timeout=1.5)
            whisper_status["server_available"] = r.status_code < 500
            if whisper_status["server_available"]:
                whisper_status["server"] = r.json()
        except Exception:
            pass

    return {
        "status": "ok",
        "llm": llm_status,
        "llm_available": llm_status.get("available", False),
        "llm_provider": llm_status.get("provider"),
        "lm_studio": lm_available,
        "espeak_ng": espeak_available,
        "tts": tts_status,
        "whisper": whisper_status,
        "lm_studio_url": settings.lm_studio_url,
    }


@app.get("/debug/llm-routing")
async def debug_llm_routing(task_type: str = "lesson_generation"):
    if not settings.debug_llm_routing_enabled:
        raise HTTPException(404, "LLM routing debug is disabled")
    from pipeline.llm_client import resolve_llm_route

    return resolve_llm_route(task_type).to_public_dict()


# ──────────────────────────────────────────────
# Core Pronunciation Analysis
# ──────────────────────────────────────────────

@app.post("/api/analyze")
async def analyze_pronunciation(
    audio: UploadFile = File(...),
    word: str = Form(...),
    word_ipa: str = Form(default=""),
    category: str = Form(default="general"),
    language: str = Form(default="el"),
):
    """
    Full pronunciation analysis pipeline:
    1. Save uploaded audio
    2. Extract user phonemes (Wav2Vec2)
    3. Get reference phonemes (eSpeak-NG)
    4. Score (GOP)
    5. Get LLM feedback
    6. Record to DB
    """
    audio_bytes = await audio.read()

    # Cheap mic-quality gate BEFORE the expensive Wav2Vec2 + scoring run. A
    # too-quiet / clipped / silent / too-short recording is a microphone problem,
    # not a pronunciation problem, so we ask for a retry instead of scoring it
    # unfairly or polluting the curriculum attempt ledger.
    from pipeline.audio_quality import assess_upload, feedback_confidence_label
    quality = assess_upload(audio_bytes, audio.filename)
    if quality.get("blocking"):
        return {
            "word": word,
            "quality_ok": False,
            "quality": quality,
            "feedback_confidence": "low",
        }

    # Save audio to temp file and convert to a clean 16 kHz mono WAV.
    wav_path, cleanup_paths = _prepare_clean_wav(audio_bytes, audio.filename)

    try:
        from concurrent.futures import ThreadPoolExecutor
        from pipeline.phoneme_extractor import extract_phonemes
        from pipeline.reference import get_reference_phonemes
        from pipeline.scorer import score_pronunciation
        from pipeline.prosody import stress_coach
        from pipeline.llm_client import _fallback_feedback

        # Run phoneme extraction (Wav2Vec2) and transcription (Whisper) in
        # parallel — both only read the same WAV — to halve the wait. The LLM
        # coaching call is NOT in this path; the client fetches it from /feedback
        # after the score is shown. Capture ASR confidence so feedback can be
        # softened when we may have misheard.
        def _do_transcribe():
            try:
                from pipeline.transcriber import transcribe
                tr = transcribe(wav_path, language=language, initial_prompt=word) or {}
                return {"heard": _clean_heard(tr.get("transcript") or ""),
                        "confidence": tr.get("confidence")}
            except Exception as exc:
                print(f"[analyze] transcription skipped: {exc}")
                return {"heard": "", "confidence": None}

        with ThreadPoolExecutor(max_workers=2) as pool:
            heard_future = pool.submit(_do_transcribe)
            user_phonemes = extract_phonemes(wav_path)
            heard_info = heard_future.result()
        heard = heard_info["heard"]
        asr_confidence = heard_info["confidence"]

        ref_phonemes = get_reference_phonemes(word, language)
        if not ref_phonemes and word_ipa:
            ref_phonemes = word_ipa.replace("/", "").split()

        if not user_phonemes:
            raise HTTPException(
                503,
                "Speech recognition is not available yet. The phoneme recognizer "
                "(torch + transformers + the Wav2Vec2 model) could not run, so your "
                "recording could not be analyzed. Install the speech dependencies in "
                "backend/venv (pip install -r requirements.txt) and make sure ffmpeg "
                "is on PATH, then try again.",
            )

        scoring = score_pronunciation(user_phonemes, ref_phonemes)
        heard_match = _words_match(heard, word) if heard else None
        # Stress coach now reads the WAV to detect the learner's actual spoken
        # stress (prosody Phase 2b), not just the reference target.
        stress = stress_coach(word, heard, wav_path=wav_path)
        confidence_label = feedback_confidence_label(
            asr_confidence, heard_match, scoring["overall_score"])

        # Word-level breakdown + readable phoneme drift labels (turns the score
        # into coaching). Reference lookup is per-word so phrases break cleanly.
        from pipeline.word_scoring import breakdown as _word_breakdown
        diag = _word_breakdown(word, scoring, lambda w: get_reference_phonemes(w, language))

        # Instant rule-based feedback for the record + immediate display; the
        # richer LM coaching is fetched separately via /api/feedback.
        feedback = _fallback_feedback(scoring, word, scoring["overall_score"])

        # Persist the learner's cleaned recording so the lab can replay
        # "what you said" and the attempt carries durable spoken evidence.
        import uuid
        learner_audio_url = ""
        try:
            ATTEMPT_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            token = uuid.uuid4().hex
            shutil.copyfile(wav_path, ATTEMPT_AUDIO_DIR / f"{token}.wav")
            learner_audio_url = f"/api/audio/attempts/{token}"
        except Exception as exc:
            print(f"[analyze] could not persist learner audio: {exc}")

        record_practice(
            word=word, word_ipa=word_ipa,
            user_phonemes=user_phonemes, reference_phonemes=ref_phonemes,
            score=scoring["overall_score"], errors=scoring["errors"],
            feedback=feedback, category=category,
        )
        update_vocab_progress(word, category, scoring["overall_score"])

        # Backend-owned CEFR evidence: a pronunciation attempt funnels through the
        # same chokepoint as everything else (mastery + streak + snapshot). Written
        # here so the frontend cannot accidentally stop recording it.
        try:
            curriculum_record_attempt({
                "concept_tag": f"a1.pronunciation.word-{word}",
                "concept_title": word,
                "level": "A1",
                "section_key": "pronunciation",
                "skill_type": "pronunciation",
                "dimension": "pronunciation",
                "source": "pronunciation_lab",
                "source_id": word,
                "greek": word,
                "user_answer": heard,
                "correct_answer": word,
                "audio_url": learner_audio_url,
                "score": scoring["overall_score"],
                "pronunciation_score": scoring["overall_score"],
                "phoneme_errors": scoring.get("errors") or [],
                "mastered": scoring["overall_score"] >= 85,
            })
        except Exception as exc:
            print(f"[analyze] CEFR record skipped: {exc}")

        return {
            "word": word,
            "quality_ok": True,
            "quality": quality,          # may carry a non-blocking warning (e.g. clipping)
            "user_phonemes": user_phonemes,
            "reference_phonemes": ref_phonemes,
            "score": scoring["overall_score"],
            "errors": scoring["errors"],
            "alignment": scoring["alignment"],
            "feedback": feedback,        # quick placeholder
            "feedback_pending": True,    # client should fetch /feedback for LM coaching
            "heard": heard,
            "heard_match": heard_match,
            "stress_coach": stress,
            "word_scores": diag["word_scores"],
            "phoneme_issues": diag["phoneme_issues"],
            "learner_audio_url": learner_audio_url,
            "asr_confidence": asr_confidence,
            "feedback_confidence": confidence_label,
        }

    finally:
        for p in cleanup_paths:
            try:
                os.unlink(p)
            except Exception:
                pass


@app.get("/api/audio/attempts/{token}")
async def get_attempt_audio(token: str):
    """Serve a persisted learner recording for the Pronunciation Lab's
    'You said it' replay. The token is a hex uuid; reject anything else so this
    can never be used to read arbitrary files (path traversal)."""
    if not re.fullmatch(r"[0-9a-f]{8,64}", token or ""):
        raise HTTPException(404, "Not found")
    path = ATTEMPT_AUDIO_DIR / f"{token}.wav"
    if not path.exists():
        raise HTTPException(404, "Not found")
    return FileResponse(str(path), media_type="audio/wav")


@app.post("/api/shadow/score")
async def shadow_score(
    audio: UploadFile = File(...),
    text: str = Form(...),
    language: str = Form(default="el"),
):
    """Acoustic shadowing: compare the learner's cadence to a native reference.

    Unlike /analyze (segmental phoneme accuracy), this scores *cadence* — timing,
    rhythm, and pausing — by comparing energy envelopes, then blends in the GOP
    phoneme match for an overall shadow score.
    """
    audio_bytes = await audio.read()

    from pipeline.audio_quality import assess_upload
    quality = assess_upload(audio_bytes, audio.filename)
    if quality.get("blocking"):
        return {"text": text, "quality_ok": False, "quality": quality}

    from pipeline.shadowing import decode_to_samples, compare_shadow
    from pipeline.speaker import synthesize_for

    wav_path, cleanup_paths = _prepare_clean_wav(audio_bytes, audio.filename)
    learner_audio_url = ""
    try:
        learner_samples, sr = decode_to_samples(audio_bytes, audio.filename, sr=16000)

        # Native reference from TTS, decoded to the same rate.
        ref_samples = []
        try:
            ref_bytes, _provider = synthesize_for(text, purpose="reference")
            if ref_bytes:
                ref_samples, _ = decode_to_samples(ref_bytes, "ref.wav", sr=16000)
        except Exception as exc:
            print(f"[shadow] reference synthesis failed: {exc}")

        acoustic = (compare_shadow(learner_samples, ref_samples, sr)
                    if len(ref_samples) else
                    {"shadow_score": 0, "timing_match": 0, "rhythm_match": 0,
                     "pause_match": 0, "duration_ratio": 0.0, "ok": False})

        # Segmental accuracy via the existing GOP path.
        phoneme_match = 0
        try:
            from pipeline.phoneme_extractor import extract_phonemes
            from pipeline.scorer import score_pronunciation
            user_ph = extract_phonemes(wav_path)
            ref_ph = get_reference_phonemes(text, language)
            if user_ph and ref_ph:
                phoneme_match = int(round(score_pronunciation(user_ph, ref_ph)["overall_score"]))
        except Exception as exc:
            print(f"[shadow] phoneme scoring skipped: {exc}")

        overall = (int(round(0.5 * acoustic["shadow_score"] + 0.5 * phoneme_match))
                   if acoustic.get("ok") else phoneme_match)

        import uuid
        try:
            ATTEMPT_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            token = uuid.uuid4().hex
            shutil.copyfile(wav_path, ATTEMPT_AUDIO_DIR / f"{token}.wav")
            learner_audio_url = f"/api/audio/attempts/{token}"
        except Exception as exc:
            print(f"[shadow] could not persist learner audio: {exc}")

        # Backend-owned evidence: a shadow take is a pronunciation attempt.
        try:
            curriculum_record_attempt({
                "concept_tag": f"a1.pronunciation.shadow-{text[:40]}",
                "concept_title": text[:60],
                "level": "A1",
                "section_key": "pronunciation",
                "skill_type": "shadow",
                "dimension": "pronunciation",
                "source": "shadowing",
                "source_id": text[:120],
                "greek": text,
                "audio_url": learner_audio_url,
                "score": overall,
                "pronunciation_score": overall,
                "mastered": overall >= 85,
            })
        except Exception as exc:
            print(f"[shadow] CEFR record skipped: {exc}")

        return {
            "text": text,
            "quality_ok": True,
            "shadow_score": overall,
            "timing_match": acoustic["timing_match"],
            "rhythm_match": acoustic["rhythm_match"],
            "pause_match": acoustic["pause_match"],
            "phoneme_match": phoneme_match,
            "duration_ratio": acoustic["duration_ratio"],
            "reference_available": bool(len(ref_samples)),
            "learner_audio_url": learner_audio_url,
        }
    finally:
        for p in cleanup_paths:
            try:
                os.unlink(p)
            except Exception:
                pass


TTS_CACHE_DIR = Path(__file__).parent / "data" / "tts_cache"
TTS_CACHE_VERSION = "v2-reference-provider"


def _tts_cache_path(normalized: str, engine, purpose, slow: bool) -> Path:
    """A stable disk path for an already-synthesized clip. Keyed only on the
    inputs that actually change the audio (normalized text + engine/purpose +
    slow), so the same word is synthesized once ever and reused everywhere."""
    raw = f"{TTS_CACHE_VERSION}|{normalized}|{engine or ''}|{purpose or ''}|{1 if slow else 0}"
    digest = hashlib.sha1(raw.encode("utf-8")).hexdigest()
    return TTS_CACHE_DIR / f"{digest}.wav"


def _build_tts_audio(text: str, engine, purpose, slow: bool) -> tuple[bytes, str, bool, str, float]:
    """Blocking TTS/cache work. Run from a worker thread, never the event loop."""
    from pipeline.speaker import normalize_tts_text, audio_duration_seconds

    normalized = normalize_tts_text(text)
    text_hash = hashlib.sha1(normalized.encode("utf-8")).hexdigest()[:16]
    cache_path = _tts_cache_path(normalized, engine, purpose, slow)
    cache_hit = cache_path.exists()

    if cache_hit:
        audio_bytes = cache_path.read_bytes()
        provider = "cache"
    else:
        # `purpose` (conversation|reference) picks the configured engine chain;
        # an explicit `engine` still overrides it.
        if purpose and not engine:
            from pipeline.speaker import synthesize_for
            audio_bytes, provider = synthesize_for(text, purpose=purpose, slow=slow)
        else:
            from pipeline.speaker import text_to_audio_bytes
            audio_bytes = text_to_audio_bytes(text, engine=engine, slow=slow)
            provider = (engine or "auto")

        if audio_bytes:
            try:
                TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
                # Write atomically so a concurrent reader never sees a partial file.
                tmp = cache_path.with_suffix(".wav.tmp")
                tmp.write_bytes(audio_bytes)
                tmp.replace(cache_path)
            except Exception as exc:
                print(f"[tts] cache write skipped: {exc}")

    return audio_bytes, provider, cache_hit, text_hash, audio_duration_seconds(audio_bytes or b"")


@app.post("/api/tts")
async def text_to_speech(payload: dict = Body(...)):
    """Convert text to speech. Greek text prefers Piper; English feedback uses Kokoro."""
    text = payload.get("text", "")
    engine = payload.get("engine")
    purpose = payload.get("purpose")
    slow = bool(payload.get("slow", False))
    if not text:
        raise HTTPException(400, "text is required")

    # Disk cache and synthesis can take milliseconds to tens of seconds. Keep
    # that blocking work off the FastAPI event loop so tabs/progress stay usable
    # while a reference clip is warming in the background.
    audio_bytes, provider, cache_hit, text_hash, duration = await run_in_threadpool(
        _build_tts_audio, text, engine, purpose, slow
    )
    if not audio_bytes:
        raise HTTPException(
            503,
            "TTS unavailable. For Greek Piper audio, install piper and add the .onnx.json config next to the .onnx model.",
        )

    headers = {
        "Content-Disposition": "inline; filename=speech.wav",
        "X-TTS-Provider": provider or "unknown",
        "X-TTS-Text-Hash": text_hash,
        "X-TTS-Duration": f"{duration:.3f}",
        "X-TTS-Slow": "1" if slow else "0",
        "X-TTS-Cache": "hit" if cache_hit else "miss",
    }
    return StreamingResponse(
        io.BytesIO(audio_bytes),
        media_type="audio/wav",
        headers=headers,
    )

@app.post("/api/feedback")
async def get_feedback_only(payload: dict = Body(...)):
    """Get LLM feedback for a phoneme analysis result (without audio upload)."""
    from pipeline.llm_client import get_llm_feedback
    from pipeline.scorer import score_pronunciation

    word = payload.get("word", "")
    user_phonemes = payload.get("user_phonemes", [])
    ref_phonemes = payload.get("reference_phonemes", [])
    language = payload.get("language", "Greek")

    scoring = score_pronunciation(user_phonemes, ref_phonemes)
    feedback = get_llm_feedback(scoring, word, language)

    return {"feedback": feedback, "score": scoring["overall_score"]}


# ──────────────────────────────────────────────
# Curriculum
# ──────────────────────────────────────────────

@app.get("/api/alphabet")
async def get_alphabet():
    return get_curriculum()["alphabet"]


@app.get("/api/vocabulary")
async def get_all_vocabulary():
    return get_curriculum()["vocabulary"]


@app.get("/api/vocabulary/{category}")
async def get_vocabulary_by_category(category: str):
    vocab = get_curriculum()["vocabulary"]
    if category not in vocab:
        raise HTTPException(404, f"Category '{category}' not found. Available: {list(vocab.keys())}")
    return vocab[category]


@app.get("/api/phrases")
async def get_phrases():
    return get_curriculum()["phrases"]


@app.get("/api/sentences")
async def get_sentences():
    return get_curriculum()["sentences"]


@app.get("/api/grammar")
async def get_grammar():
    return get_curriculum()["grammar"]


@app.get("/api/grammar/{section}")
async def get_grammar_section(section: str):
    grammar = get_curriculum()["grammar"]
    if section not in grammar:
        raise HTTPException(404, f"Section '{section}' not found.")
    return grammar[section]


@app.get("/api/pronunciation-rules")
async def get_pronunciation_rules():
    return get_curriculum()["pronunciation_rules"]


# ──────────────────────────────────────────────
# Progress & Spaced Repetition
# ──────────────────────────────────────────────

@app.get("/api/progress")
async def get_progress():
    return get_progress_stats()


@app.get("/api/review/due")
async def get_due_review():
    return get_due_words()


@app.post("/api/practice")
async def record_manual_practice(payload: dict = Body(...)):
    """Record a vocabulary practice session (without audio analysis)."""
    word = payload.get("word", "")
    score = payload.get("score", 0)
    category = payload.get("category", "general")

    if not word:
        raise HTTPException(400, "word is required")

    update_vocab_progress(word, category, score)
    return {"status": "recorded"}


# ──────────────────────────────────────────────
# Local AI Tutor
# ──────────────────────────────────────────────

@app.get("/api/tutor/context")
async def get_tutor_context():
    """Return the learner snapshot used by the local tutor."""
    return {
        "progress": get_progress_stats(),
        "due_words": get_due_words(),
        "generated_practices": list_generated_practices(limit=10),
        "categories": list(get_curriculum().get("vocabulary", {}).keys()),
    }


@app.post("/api/tutor/generate")
async def generate_tutor_practice(payload: dict = Body(...)):
    """Generate and optionally save a structured practice unit."""
    from pipeline.practice_generator import generate_practice_lesson

    user_request = payload.get("request", "").strip()
    category = payload.get("category", "mixed")
    skill = payload.get("skill", "mixed")
    difficulty = payload.get("difficulty", "beginner")
    minutes = int(payload.get("minutes", 15))
    save = payload.get("save", True)

    lesson = generate_practice_lesson(
        user_request=user_request,
        category=category,
        skill=skill,
        difficulty=difficulty,
        minutes=minutes,
        curriculum=get_curriculum(),
        progress=get_progress_stats(),
        due_words=get_due_words(),
    )

    if not save:
        return {"lesson": lesson, "practice": None}

    practice = save_generated_practice(
        lesson=lesson,
        request=user_request or lesson.get("focus", ""),
        category=category,
        skill=skill,
        difficulty=difficulty,
    )
    return {"lesson": practice["lesson"], "practice": practice}


@app.post("/api/tutor/recommend")
async def recommend_tutor_next_steps():
    """Suggest next steps from progress, due reviews, and generated history."""
    from pipeline.practice_generator import recommend_next_steps

    result = recommend_next_steps(
        curriculum=get_curriculum(),
        progress=get_progress_stats(),
        due_words=get_due_words(),
        generated_history=list_generated_practices(limit=20),
    )
    return result


@app.get("/api/tutor/practices")
async def get_generated_practices():
    return list_generated_practices(limit=30)


@app.get("/api/tutor/practices/{practice_id}")
async def get_one_generated_practice(practice_id: int):
    practice = get_generated_practice(practice_id)
    if not practice:
        raise HTTPException(404, "Generated practice not found")
    return practice


@app.post("/api/tutor/practices/{practice_id}/complete")
async def complete_one_generated_practice(practice_id: int):
    practice = complete_generated_practice(practice_id)
    if not practice:
        raise HTTPException(404, "Generated practice not found")
    return practice


# ──────────────────────────────────────────────
# Home greeting (talking avatar)
# ──────────────────────────────────────────────

@app.get("/api/home")
async def home():
    """The whole Home payload, served from the in-memory snapshot.

    Deterministic and LLM-free: this is a derived view over the attempt /
    mastery_* tables, computed on write and hydrated at startup. Zero per-request
    aggregation, zero AI calls."""
    from pipeline import learner_state

    return learner_state.get_snapshot(get_curriculum_safe_or_none())


@app.get("/api/home/greeting")
async def home_greeting():
    """A greeting question for the avatar. DETERMINISTIC — never calls the LLM, so
    opening (or reloading) Home never spends tokens. A fresh question is minted
    from the rotating bank and folded into the snapshot."""
    from pipeline import learner_state

    greeting = learner_state.refresh_greeting()
    asked = list_home_questions(limit=20)
    return {
        **greeting,
        "past_answers": [
            {"question": a["question"], "answer": a["answer"]}
            for a in asked if a.get("answer")
        ][:5],
    }


@app.post("/api/home/answer")
async def home_answer(payload: dict = Body(...)):
    question_id = payload.get("id")
    answer = (payload.get("answer") or "").strip()
    if not question_id:
        raise HTTPException(400, "id is required")
    updated = answer_home_question(int(question_id), answer)
    if not updated:
        raise HTTPException(404, "Question not found")
    return {"status": "saved"}


# ──────────────────────────────────────────────
# Adaptive pronunciation
# ──────────────────────────────────────────────

@app.post("/api/pronunciation/next")
async def pronunciation_next(payload: dict = Body(...)):
    """Return the next practice item: a fresh (harder) word or a word-in-a-sentence."""
    from pipeline.practice_generator import generate_word

    category = payload.get("category", "greetings")
    difficulty = payload.get("difficulty", "medium")
    exclude = payload.get("mastered_words", []) or payload.get("exclude", [])
    in_sentence = bool(payload.get("in_sentence", False))

    item = generate_word(
        category=category,
        difficulty=difficulty,
        exclude=exclude,
        in_sentence=in_sentence,
        curriculum=get_curriculum(),
    )
    saved = save_generated_item(
        kind="word",
        greek=item.get("greek", ""),
        english=item.get("english", ""),
        ipa=item.get("ipa", ""),
        transliteration=item.get("transliteration", ""),
        sentence=item.get("sentence", ""),
        category=category,
        difficulty=difficulty,
        source=item.get("source", "fallback"),
    )
    item["id"] = saved["id"]
    return item


# ──────────────────────────────────────────────
# Sentence generator
# ──────────────────────────────────────────────

@app.post("/api/sentences/generate")
async def sentences_generate(payload: dict = Body(...)):
    from pipeline.practice_generator import generate_sentences

    theme = payload.get("theme", "everyday life")
    difficulty = payload.get("difficulty", "beginner")
    count = int(payload.get("count", 5))

    sentences = generate_sentences(theme, difficulty, count, get_curriculum())
    saved = []
    for s in sentences:
        row = save_generated_item(
            kind="sentence",
            greek=s.get("greek", ""),
            english=s.get("english", ""),
            ipa=s.get("ipa", ""),
            transliteration=s.get("transliteration", ""),
            category="sentence",
            difficulty=difficulty,
            source=s.get("source", "fallback"),
        )
        saved.append({**s, "id": row["id"]})
    return {"sentences": saved, "theme": theme, "difficulty": difficulty}


@app.get("/api/sentences/saved")
async def sentences_saved():
    return list_generated_items(kind="sentence", limit=50)


# ──────────────────────────────────────────────
# Media studio — songs + video transcripts
# ──────────────────────────────────────────────

@app.get("/api/media")
async def media_list(kind: str | None = None):
    return list_media_items(kind=kind if kind in {"song", "video"} else None)


@app.get("/api/media/{media_id}")
async def media_detail(media_id: int):
    item = get_media_item(media_id)
    if not item:
        raise HTTPException(status_code=404, detail="Media item not found")
    return item


@app.post("/api/media/analyze")
async def media_analyze(payload: dict = Body(...)):
    from pipeline.media import analyze_media, build_lesson_plan

    kind = "song" if payload.get("kind") == "song" else "video"
    title = str(payload.get("title") or "").strip()
    artist = str(payload.get("artist") or "").strip()
    source_url = str(payload.get("source_url") or "").strip()
    text = str(payload.get("text") or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Paste the lyrics or transcript first.")

    try:
        analysis = analyze_media(kind, title, text, get_curriculum_safe())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    lessons = build_lesson_plan(analysis)
    item = save_media_item(
        kind=kind,
        title=analysis.get("title") or title or ("Song" if kind == "song" else "Video"),
        analysis=analysis,
        raw_text=text,
        artist=artist,
        source_url=source_url,
        level=analysis.get("overall_level") or "A1",
        source=analysis.get("source") or "fallback",
        lessons=lessons,
    )
    return item


@app.post("/api/media/lessons/{lesson_id}/exercises")
async def media_lesson_exercises(lesson_id: int):
    """Generate (once, then cache) the interactive exercise set for a lesson."""
    from pipeline.media import MEDIA_EXERCISE_VERSION, build_exercises, media_exercises_fresh

    lesson = get_media_lesson(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    payload = lesson.get("payload") or {}
    if media_exercises_fresh(payload):
        return {
            "exercises": payload["exercises"],
            "cached": True,
            "exercise_version": payload.get("exercise_version") or MEDIA_EXERCISE_VERSION,
        }

    items = payload.get("items") or []
    if not items:
        return {"exercises": [], "cached": False, "exercise_version": MEDIA_EXERCISE_VERSION}

    exercises = build_exercises(items, get_curriculum_safe())
    payload["exercise_version"] = MEDIA_EXERCISE_VERSION
    payload["exercises"] = exercises
    update_media_lesson_payload(lesson_id, payload)
    return {"exercises": exercises, "cached": False, "exercise_version": MEDIA_EXERCISE_VERSION}


@app.post("/api/media/lessons/{lesson_id}/complete")
async def media_lesson_complete(lesson_id: int, payload: dict = Body(default={})):
    from pipeline.media import LESSON_CONCEPT
    from pipeline.media_feedback import merge_media_vocabulary

    lesson = get_media_lesson(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    score = float(payload.get("score") or 0)
    score = max(0.0, min(100.0, score))

    # Per-word results feed the FSRS spaced-repetition store, so a word you miss
    # here becomes "due" and shows up as a weak word in future generated lessons.
    word_results = payload.get("word_results") or []
    section_key, _ = LESSON_CONCEPT.get(lesson["kind"], ("vocabulary", "vocabulary"))
    media_for_cat = get_media_item(lesson["media_id"]) or {}
    category = f"media-{media_for_cat.get('kind', 'song')}"
    for wr in word_results:
        greek = str(wr.get("greek") or "").strip()
        if not greek:
            continue
        try:
            update_vocab_progress(greek, category, float(wr.get("score") or 0))
        except Exception as exc:
            print(f"[media] vocab progress skipped for {greek!r}: {exc}")

    # Media feedback loop: fold extracted vocabulary into the main FSRS pool so
    # words from songs/videos surface later in Study Next, quick sessions, and
    # review queues (not just this one-off lesson).
    media_kind = media_for_cat.get("kind", "song")
    payload_items = (lesson.get("payload") or {}).get("items") or []
    merge_result = {}
    try:
        merge_result = merge_media_vocabulary(lesson["media_id"], payload_items, media_kind=media_kind)
    except Exception as exc:
        print(f"[media] vocabulary merge skipped: {exc}")

    report = payload.get("report") if isinstance(payload.get("report"), dict) else {}
    result = complete_media_lesson(lesson_id, score, report=report)

    # Feed the same CEFR progress engine the dashboard reads.
    media = media_for_cat
    _, skill_type = LESSON_CONCEPT.get(lesson["kind"], ("vocabulary", "vocabulary"))
    media_title = (media or {}).get("title") or "media"
    try:
        curriculum_record_attempt({
            "concept_tag": f"a1.{section_key}.media-{lesson['media_id']}",
            "concept_title": f"{media_title}: {lesson['title']}",
            "level": (media or {}).get("level") or "A1",
            "section_key": section_key,
            "skill_type": skill_type,
            "dimension": section_key,
            "source": "media",
            "source_id": str(lesson["media_id"]),
            "score": score,
            "user_answer": "",
            "correct_answer": "",
            "ai_feedback": payload.get("note") or (
                f"Mastery report: {report.get('correct', 0)}/{report.get('total', 0)} checks correct; "
                f"{len(report.get('weakWords') or [])} weak words."
                if report else ""
            ),
            "mastered": score >= 85,
        })
    except Exception as exc:
        print(f"[media] progress record skipped: {exc}")

    result["progress_recorded"] = True
    result["vocabulary_merge"] = merge_result
    return result


@app.delete("/api/media/{media_id}")
async def media_delete(media_id: int):
    return {"deleted": delete_media_item(media_id)}


# ──────────────────────────────────────────────
# Learn Path — interactive node lessons
# ──────────────────────────────────────────────

@app.get("/api/learn/progress")
async def learn_progress():
    return list_learn_nodes()


@app.get("/api/learner/needs")
async def learner_needs(limit: int = 20):
    """Rank concept×dimension learning needs from durable evidence."""
    from pipeline import need
    return {"needs": need.ranked_needs(limit=max(1, min(100, int(limit or 20))))}


@app.get("/api/progression/next")
async def progression_next():
    """Expose the progression controller's current decision for inspection."""
    from pipeline import progression
    action = progression.next_action()
    return {
        "frontier": progression.mastery_frontier(),
        "next_action": action,
        "lesson_slots": progression.lesson_slots(action=action),
    }


@app.get("/api/learn/path")
async def learn_path():
    """The canonical Learn Path graph with authoritative unlock state, computed
    server-side from stored node results (single source of truth for the UI)."""
    from pipeline import learn_path as learn_path_module
    return learn_path_module.path_state()


@app.post("/api/learn/node/lesson")
async def learn_node_lesson(payload: dict = Body(...)):
    """Generate (once, then cache) the interactive lesson for a Learn Path node,
    following the node's selected ``lesson_shape`` (Phase 3)."""
    from pipeline import lesson_shapes
    from pipeline.media import (
        build_node_exercises,
        has_onboarding_policy,
        is_onboarding_unit,
        onboarding_pass_condition,
        unit1_exercises_fresh,
    )
    from pipeline.curated_lessons import curated_exercises_fresh, is_curated_node
    from pipeline import ability, dedup, gen_validate, progression
    from pipeline.llm_client import get_llm_status

    node_key = str(payload.get("node_key") or "").strip()
    if not node_key:
        raise HTTPException(status_code=400, detail="node_key is required")
    kind = str(payload.get("kind") or "lesson")
    caption = str(payload.get("caption") or "")
    unit_id = str(payload.get("unit_id") or "")
    near_checkpoint = bool(payload.get("near_checkpoint"))
    concept_tag = f"learn.{node_key}"
    try:
        progression_action = progression.next_action()
    except Exception as exc:  # pragma: no cover - defensive
        print(f"[learn] progression action skipped: {exc}")
        progression_action = {}
    try:
        target_b = ability.estimate(concept_tag, kind).target_core
    except Exception:
        target_b = None

    # Onboarding (Unit 1) keeps its coached lesson; everything else picks a shape
    # from deterministic learner state (Mastery Engine §10).
    if is_onboarding_unit(unit_id):
        shape, shape_reason = "new_concept", "Coached onboarding lesson."
        pass_condition = onboarding_pass_condition(unit_id, kind)
    else:
        try:
            from pipeline import learner_state
            snapshot = learner_state.get_snapshot(get_curriculum_safe_or_none()) or {}
        except Exception:
            snapshot = {}
        signals = lesson_shapes.signals_from_snapshot(snapshot, near_checkpoint)
        shape, shape_reason = lesson_shapes.pick_shape(kind, signals)
        pass_condition = lesson_shapes.pass_condition(shape, kind)

    existing = get_learn_node(node_key)
    if existing and existing.get("exercises"):
        if not (is_onboarding_unit(unit_id) and not has_onboarding_policy(existing["exercises"])):
            # Unit 1 exercises must also pass the freshness check (v2+)
            onboarding_stale = is_onboarding_unit(unit_id) and not unit1_exercises_fresh(existing["exercises"])
            curated_stale = (
                not is_onboarding_unit(unit_id)
                and is_curated_node(node_key, unit_id)
                and not curated_exercises_fresh(existing["exercises"])
            )
            if onboarding_stale or curated_stale:
                pass  # fall through to regeneration
            else:
                cached_shape = existing.get("lesson_shape") or shape
                served = dedup.prepare_served_exercises(
                    existing["exercises"],
                    lesson_id=node_key,
                    concept_tag=concept_tag,
                    dimension=kind,
                )
                validation = gen_validate.validate_lesson(
                    served,
                    lesson_id=node_key,
                    concept_tag=concept_tag,
                    target_b=target_b,
                    tolerance=2.0,
                )
                return {
                    "exercises": validation.exercises or served,
                    "cached": True,
                    "status": existing["status"],
                    "lesson_shape": cached_shape,
                    "shape_reason": existing.get("shape_reason") or shape_reason,
                    "pass_condition": (onboarding_pass_condition(unit_id, kind)
                                       if is_onboarding_unit(unit_id)
                                       else lesson_shapes.pass_condition(cached_shape, kind)),
                    "generation_validation": validation.as_dict(),
                    "progression_action": progression_action,
                    "lesson_slots": progression.lesson_slots(action=progression_action),
                }

    exercises = build_node_exercises(kind, caption, get_curriculum_safe(), unit_id=unit_id, shape=shape,
                                     node_key=node_key)
    valid, errors = lesson_shapes.validate_lesson(exercises, shape)
    if not valid:
        # Deterministic builder should always be valid; fall back to the full
        # shape rather than serving a malformed node.
        print(f"[learn] shape {shape} invalid for {node_key}: {errors}; using new_concept")
        shape, shape_reason = "new_concept", "Fallback to full lesson."
        exercises = build_node_exercises(kind, caption, get_curriculum_safe(), unit_id=unit_id, shape=shape,
                                         node_key=node_key)
        pass_condition = lesson_shapes.pass_condition(shape, kind)

    validation = gen_validate.validate_lesson(
        exercises,
        lesson_id=node_key,
        concept_tag=concept_tag,
        target_b=target_b,
        tolerance=2.0,
    )
    if validation.exercises:
        exercises = validation.exercises
    if not validation.ok:
        # Validation is wired as a report-first gate for now. Hard replacement is
        # Phase H/G2 once the generator can produce structurally valid variants
        # instead of dropping required lesson-shape slots.
        print(f"[learn] validation warnings for {node_key}: {validation.errors}")

    exercises = dedup.prepare_served_exercises(
        exercises,
        lesson_id=node_key,
        concept_tag=concept_tag,
        dimension=kind,
    )
    source = get_llm_status().get("provider") or "fallback"
    save_learn_node_exercises(node_key, unit_id, kind, caption, exercises, source,
                              lesson_shape=shape, shape_reason=shape_reason)
    return {
        "exercises": exercises,
        "cached": False,
        "status": (existing or {}).get("status", "available"),
        "lesson_shape": shape,
        "shape_reason": shape_reason,
        "pass_condition": pass_condition,
        "generation_validation": validation.as_dict(),
        "progression_action": progression_action,
        "lesson_slots": progression.lesson_slots(action=progression_action),
    }


@app.post("/api/learn/node/complete")
async def learn_node_complete(payload: dict = Body(...)):
    node_key = str(payload.get("node_key") or "").strip()
    if not node_key:
        raise HTTPException(status_code=400, detail="node_key is required")
    kind = str(payload.get("kind") or "lesson")
    caption = str(payload.get("caption") or "")
    unit_id = str(payload.get("unit_id") or "")
    attempts = payload.get("attempts")
    level = (unit_id.split("-", 1)[0] if unit_id else (node_key.split("-", 1)[0] if "-" in node_key else "A1")).upper()

    if isinstance(attempts, list) and attempts:
        # ── Authoritative path ──────────────────────────────────────────────
        # Re-grade verifiable exercises server-side against the *cached* node and
        # apply the shape's pass condition. The client's score is advisory only.
        from pipeline import grading
        node = get_learn_node(node_key) or {}
        node_exercises = node.get("exercises") or []
        shape = node.get("lesson_shape") or "new_concept"
        graded = grading.grade_node(node_exercises, attempts, shape, kind)
        score = graded["score"]
        passed = graded["passed"]
        mastered = graded["mastered"]
        word_results = graded["word_results"]
        report = {
            "correct": graded["correct"],
            "total": graded["total"],
            "weakWords": graded["weak_words"],
            "dimensions": graded["dimensions"],
            "passed": passed,
            "score": score,
            "authoritative": True,
        }
        # Durable per-exercise evidence — written by the backend, so a frontend
        # rewrite can never silently drop learning history.
        section0 = "speaking" if kind in {"pronunciation", "conversation_challenge"} else "vocabulary"
        try:
            record_exercise_attempts(
                graded["graded"], source="learn", node_key=node_key, unit_id=unit_id,
        concept_tag=f"{level.lower()}.{section0}.learn-{node_key}",
            )
        except Exception as exc:
            print(f"[learn] exercise evidence skipped: {exc}")
    else:
        # ── Legacy path (client-reported score; preserved for back-compat) ───
        score = max(0.0, min(100.0, float(payload.get("score") or 0)))
        passed = True
        mastered = score >= 85
        word_results = payload.get("word_results") or []
        report = payload.get("report") if isinstance(payload.get("report"), dict) else {}

    # Per-word spaced-repetition progress (feeds future generated lessons).
    for wr in word_results:
        greek = str(wr.get("greek") or "").strip()
        if greek:
            try:
                update_vocab_progress(greek, "learn-path", float(wr.get("score") or 0))
            except Exception as exc:
                print(f"[learn] vocab progress skipped for {greek!r}: {exc}")

    # Mastery gate: a passed node unlocks the next; a failed attempt still records
    # evidence (above) but leaves the node replayable.
    node_status = "completed" if passed else "attempted"
    result = complete_learn_node(node_key, score, unit_id=unit_id, kind=kind,
                                 caption=caption, report=report, status=node_status)

    # Feed the CEFR engine so Learn Path practice shows on the dashboard too.
    section_key = "speaking" if kind in {"pronunciation", "conversation_challenge"} else "vocabulary"
    base_concept_tag = f"{level.lower()}.{section_key}.learn-{node_key}"
    dimensions = report.get("dimensions") if isinstance(report, dict) else None
    try:
        curriculum_record_attempt({
            "concept_tag": base_concept_tag,
            "concept_title": caption or "Learn Path node",
            "level": level,
            "section_key": section_key,
            "skill_type": section_key,
            "dimension": section_key if not isinstance(dimensions, dict) or not dimensions else "",
            "source": "learn",
            "source_id": node_key,
            "score": score,
            "ai_feedback": (
                f"Mastery report: {report.get('correct', 0)}/{report.get('total', 0)} checks correct; "
                f"{len(report.get('weakWords') or [])} weak words."
                if report else ""
            ),
            "mastered": mastered,
        })
    except Exception as exc:
        print(f"[learn] progress record skipped: {exc}")

    # Route each touched mastery dimension to its CEFR section so listening /
    # reading / vocabulary / grammar / pronunciation practice lands where it
    # belongs (Mastery Engine §3 scoring_target → mastery routing).
    if isinstance(dimensions, dict):
        from pipeline import exercise_types
        for dim, stats in dimensions.items():
            if not isinstance(stats, dict):
                continue
            sec = exercise_types.dimension_to_section(dim)
            dimension_key = exercise_types.dimension_key(dim)
            try:
                dim_score = float(stats.get("score") or 0)
                curriculum_record_attempt({
                    "concept_tag": base_concept_tag,
                    "concept_title": caption or "Learn Path node",
                    "level": level,
                    "section_key": sec,
                    "skill_type": sec,
                    "dimension": dimension_key,
                    "source": "learn",
                    "source_id": node_key,
                    "score": dim_score,
                    "mastered": dim_score >= 85,
                })
            except Exception as exc:
                print(f"[learn] dimension record skipped for {dim}: {exc}")
    result["progress_recorded"] = True
    result["passed"] = passed
    result["mastered"] = mastered
    result["report"] = report
    # Surface the (idempotent) streak event so the path can celebrate a milestone.
    try:
        from pipeline import learner_state
        result["retention"] = (learner_state.get_snapshot(get_curriculum_safe_or_none()) or {}).get("retention")
    except Exception as exc:
        print(f"[learn] retention surface skipped: {exc}")
    return result


# ──────────────────────────────────────────────
# Retention — streak, earned freezes, daily goal, low-floor session
# ──────────────────────────────────────────────

@app.post("/api/exercise/score")
async def exercise_score(payload: dict = Body(...)):
    """Server-authoritative scoring for verifiable types (dictation: accent-
    tolerant exact_match). Returns the score + the mastery dimension it routes to
    (Mastery Engine §3). Choice/mic types score client-side and are not sent here."""
    from pipeline import exercise_types

    ex_type = str(payload.get("type") or "dictation")
    response = str(payload.get("response") or "")
    answer = str(payload.get("answer") or "")
    variants = payload.get("variants") if isinstance(payload.get("variants"), list) else []

    if ex_type == "dictation":
        result = exercise_types.score_dictation(response, answer, variants, partial=True)
        score = result["score"]
    else:
        score = 100.0 if exercise_types.normalize(response) == exercise_types.normalize(answer) else 0.0
    return {
        "type": ex_type,
        "score": score,
        "correct": score >= 100.0,
        "scoring_target": exercise_types.scoring_target(ex_type),
        "mastery_dimension": exercise_types.mastery_dimension(ex_type, payload.get("modality")),
    }


@app.post("/api/retention/quick/start")
async def retention_quick_start(payload: dict = Body(default={})):
    """Build the ~2-minute low-floor session (deterministic, no LLM). Returns a
    tiny recognition set drawn from due reviews + curriculum vocabulary."""
    from pipeline import dedup, retention

    concept_tag = str(payload.get("concept_tag") or "a1.review.quick")[:160]
    section_key = str(payload.get("section_key") or "vocabulary")[:60]
    exercises = retention.build_quick_exercises(get_curriculum_safe(), get_due_words(), limit=4)
    exercises = dedup.prepare_served_exercises(
        exercises,
        lesson_id=f"quick.{concept_tag}",
        concept_tag=concept_tag,
        dimension=section_key,
    )
    return {
        "exercises": exercises,
        "concept_tag": concept_tag,
        "section_key": section_key,
        "estimated_minutes": 2,
    }


@app.post("/api/retention/quick/complete")
async def retention_quick_complete(payload: dict = Body(...)):
    """Complete the low-floor session: record a CEFR attempt (counts toward the
    mastery pool) and mark the streak (via the attempt chokepoint). Returns the
    refreshed retention block + today's streak event for celebration."""
    score = max(0.0, min(100.0, float(payload.get("score") or 0)))
    concept_tag = str(payload.get("concept_tag") or "a1.review.quick")[:160]
    section_key = str(payload.get("section_key") or "vocabulary")[:60]

    # Clear any due words the learner actually answered.
    for wr in (payload.get("word_results") or []):
        greek = str(wr.get("greek") or "").strip()
        if greek:
            try:
                update_vocab_progress(greek, "quick-session", float(wr.get("score") or 0))
            except Exception as exc:
                print(f"[retention] vocab progress skipped for {greek!r}: {exc}")

    # Recording the attempt funnels through the chokepoint → marks the streak and
    # contributes to the 50-example mastery pool, then rebuilds the snapshot.
    curriculum_record_attempt({
        "concept_tag": concept_tag,
        "concept_title": "Quick 2-minute session",
        "level": "A1",
        "section_key": section_key,
        "skill_type": section_key,
        "dimension": section_key,
        "source": "quick",
        "source_id": concept_tag,
        "score": score,
        "mastered": score >= 85,
    })

    from pipeline import learner_state
    snapshot = learner_state.get_snapshot(get_curriculum_safe_or_none()) or {}
    return {
        "ok": True,
        "score": score,
        "retention": snapshot.get("retention"),
        "pool": (snapshot.get("retention") or {}).get("pool"),
    }


@app.post("/api/retention/goal")
async def retention_set_goal(payload: dict = Body(...)):
    """Set the learner's mastery-based daily goal (never time/points)."""
    from pipeline import retention

    result = retention.set_daily_goal(str(payload.get("goal") or ""))
    # Rebuild the snapshot so Home reflects the new goal immediately.
    try:
        from pipeline import learner_state
        learner_state.recompute_and_store(get_curriculum_safe_or_none())
    except Exception as exc:
        print(f"[retention] snapshot refresh after goal change skipped: {exc}")
    return result


# ──────────────────────────────────────────────
# Conversation practice
# ──────────────────────────────────────────────

# CEFR Curriculum Dashboard

@app.get("/api/curriculum/current/progress")
async def curriculum_progress():
    return curriculum_current_progress(get_curriculum_safe())


@app.get("/api/curriculum/current/recommendations")
async def curriculum_recommendations():
    return curriculum_current_recommendations(get_curriculum_safe())


@app.get("/api/curriculum/current/section/{section_key}")
async def curriculum_section(section_key: str):
    return curriculum_section_detail(get_curriculum_safe(), section_key)


@app.post("/api/curriculum/attempts")
async def curriculum_attempts(payload: dict = Body(...)):
    try:
        return curriculum_record_attempt(payload)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "progress_unavailable",
                "message": f"Could not save curriculum attempt: {exc}",
            },
        )


@app.post("/api/curriculum/remediation")
async def curriculum_remediation_endpoint(payload: dict = Body(...)):
    try:
        return curriculum_remediation(get_curriculum_safe(), payload)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "fallback_mode",
                "message": f"Remediation fell back or is unavailable: {exc}",
            },
        )


@app.post("/api/curriculum/current/lesson/start")
async def curriculum_lesson_start(payload: dict = Body(...)):
    try:
        return curriculum_start_lesson(get_curriculum_safe(), payload)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "provider_unavailable",
                "message": f"Could not generate the recommended lesson: {exc}",
            },
        )


@app.get("/api/curriculum/current/daily-plan")
async def curriculum_daily_plan_get():
    return curriculum_daily_plan(get_curriculum_safe(), refresh=False)


@app.post("/api/curriculum/current/daily-plan/refresh")
async def curriculum_daily_plan_refresh():
    return curriculum_daily_plan(get_curriculum_safe(), refresh=True)


@app.post("/api/curriculum/current/level-check/start")
async def curriculum_level_check_start():
    return curriculum_start_level_check(get_curriculum_safe())


@app.post("/api/curriculum/current/level-check/submit")
async def curriculum_level_check_submit(payload: dict = Body(...)):
    check_id = payload.get("check_id") or payload.get("id")
    if not check_id:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "curriculum_validation_failed",
                "message": "Level-check submit requires check_id.",
            },
        )
    return curriculum_submit_level_check(get_curriculum_safe(), int(check_id), payload)


def _score_spoken_turn(audio_bytes: bytes, filename: str, language: str = "el"):
    """Transcribe a spoken turn and score how well it was pronounced.

    There is no fixed target in free conversation, so we score the learner's
    phonemes against the reference phonemes of what Whisper heard them say.
    Returns (heard, pron_score, errors).
    """
    from pipeline.phoneme_extractor import extract_phonemes
    from pipeline.reference import get_reference_phonemes
    from pipeline.scorer import score_pronunciation
    from pipeline.transcriber import transcribe

    wav_path, cleanup_paths = _prepare_clean_wav(audio_bytes, filename)
    try:
        heard = _clean_heard((transcribe(wav_path, language=language) or {}).get("transcript") or "")
        if not heard:
            return "", None, []
        user_phonemes = extract_phonemes(wav_path)
        ref_phonemes = get_reference_phonemes(heard, language)
        if not user_phonemes or not ref_phonemes:
            return heard, None, []
        scoring = score_pronunciation(user_phonemes, ref_phonemes)
        return heard, scoring["overall_score"], scoring["errors"]
    finally:
        for p in cleanup_paths:
            try:
                os.unlink(p)
            except Exception:
                pass


@app.get("/api/conversation/scenarios")
async def conversation_scenarios():
    return list_scenarios(limit=30)


@app.post("/api/conversation/scenarios/generate")
async def conversation_scenarios_generate(payload: dict = Body(...)):
    from pipeline.conversation import generate_scenarios

    count = int(payload.get("count", 3))
    user_request = (payload.get("request") or "").strip()
    scenarios = generate_scenarios(
        progress=get_progress_stats(),
        history=list_scenarios(limit=20),
        count=count,
        user_request=user_request,
    )
    saved = [
        save_scenario(
            title=s["title"], description=s.get("description", ""),
            level=s.get("level", "A1"), category=s.get("category", "general"),
            persona=s.get("persona", "Eleni"),
            opening_line_el=s.get("opening_line_el", ""),
            opening_line_en=s.get("opening_line_en", ""),
            source=s.get("source", "fallback"),
        )
        for s in scenarios
    ]
    return saved


@app.post("/api/conversation/start")
async def conversation_start(payload: dict = Body(...)):
    """Start a conversation from a saved scenario (or a freeform request)."""
    from pipeline.conversation import generate_scenarios

    scenario_id = payload.get("scenario_id")
    scenario = get_scenario(int(scenario_id)) if scenario_id else None

    if not scenario:
        # Freeform: synthesise a one-off scenario from the typed request.
        request = (payload.get("request") or "Have a friendly chat in Greek").strip()
        generated = generate_scenarios(
            progress=get_progress_stats(), history=[], count=1, user_request=request,
        )
        s = generated[0]
        scenario = save_scenario(
            title=s["title"], description=s.get("description", ""),
            level=s.get("level", "A1"), category=s.get("category", "general"),
            persona=s.get("persona", "Eleni"),
            opening_line_el=s.get("opening_line_el", ""),
            opening_line_en=s.get("opening_line_en", ""),
            source=s.get("source", "fallback"),
        )

    mark_scenario_chosen(scenario["id"])
    convo = create_conversation(
        scenario_id=scenario["id"],
        scenario_title=scenario["title"],
        persona=scenario.get("persona", "Eleni"),
    )
    # Seed the opening line as the first bot turn.
    if scenario.get("opening_line_el"):
        add_turn(
            convo["id"], role="bot",
            text_el=scenario["opening_line_el"],
            text_en=scenario.get("opening_line_en", ""),
        )
    return {"conversation": get_conversation(convo["id"]), "scenario": scenario}


@app.post("/api/conversation/{conversation_id}/turn")
async def conversation_turn(
    conversation_id: int,
    audio: UploadFile = File(default=None),
    text: str = Form(default=""),
    language: str = Form(default="el"),
):
    """Add a learner turn (spoken or typed), then return the bot's reply."""
    from pipeline.conversation import reply as conversation_reply

    convo = get_conversation(conversation_id)
    if not convo:
        raise HTTPException(404, "Conversation not found")
    if convo.get("status") != "active":
        raise HTTPException(400, "Conversation already finished")

    # FAST path: transcribe only (no phoneme scoring here — that happens at Finish),
    # and keep the audio so it can be scored later.
    heard, audio_path = "", None
    if audio is not None:
        audio_bytes = await audio.read()
        # Bias decoding with the last bot line so the recogniser expects the
        # vocabulary/register of this conversation.
        prior = [t for t in convo["turns"] if t.get("role") == "bot"]
        prompt = prior[-1]["text_el"] if prior else ""
        heard, audio_path = _transcribe_and_store(
            audio_bytes, audio.filename, conversation_id, language, initial_prompt=prompt)

    user_text = (text or "").strip() or heard
    if not user_text:
        raise HTTPException(400, "No speech recognised and no text provided.")

    add_turn(
        conversation_id, role="user", text_el=user_text,
        heard=heard or user_text, audio_path=audio_path,
    )

    scenario = get_scenario(convo["scenario_id"]) if convo.get("scenario_id") else {}
    scenario = scenario or {"persona": convo.get("persona", "Eleni"), "level": "A1",
                            "title": convo.get("scenario_title", "")}
    turns = get_conversation(conversation_id)["turns"]
    bot = conversation_reply(scenario, turns, get_progress_stats())
    add_turn(conversation_id, role="bot", text_el=bot["text_el"], text_en=bot.get("text_en", ""))

    return {
        "heard": heard,
        "user_text": user_text,
        "bot": {"text_el": bot["text_el"], "text_en": bot.get("text_en", ""), "source": bot.get("source", "")},
        "conversation": get_conversation(conversation_id),
    }


@app.post("/api/conversation/{conversation_id}/finish")
async def conversation_finish(conversation_id: int):
    from pipeline.conversation import report as conversation_report
    from pipeline.conversation import flag_grammar_errors
    from pipeline.conversation import build_recast_prompts
    from pipeline.obsidian import write_conversation_report, update_learner_profile

    convo = get_conversation(conversation_id)
    if not convo:
        raise HTTPException(404, "Conversation not found")

    # DEEP path: score every spoken turn now (Whisper already ran at turn time;
    # here we run the heavier phoneme analysis on each stored WAV).
    for turn in convo["turns"]:
        if turn.get("role") == "user" and turn.get("pron_score") is None and turn.get("audio_path"):
            score, errors = _score_wav_file(turn["audio_path"], turn.get("heard") or turn.get("text_el"))
            if score is not None:
                update_turn_scoring(turn["id"], score, errors)

    convo = get_conversation(conversation_id)  # reload with backfilled scores
    turns = convo["turns"]
    pron_scores = [t["pron_score"] for t in turns if t.get("pron_score") is not None]
    rep = conversation_report(turns, pron_scores, get_progress_stats())
    overall = rep.get("overall_pronunciation", rep.get("overall", 0))
    if convo.get("scenario_id"):
        mark_scenario_completed(convo["scenario_id"])

    # Backend-owned CEFR evidence for speaking practice (was previously only a
    # report write — the dashboard never saw conversation work).
    if pron_scores:
        try:
            curriculum_record_attempt({
                "concept_tag": f"a1.speaking.conversation-{conversation_id}",
                "concept_title": convo.get("scenario_title") or "Conversation",
                "level": "A1",
                "section_key": "speaking",
                "skill_type": "speaking",
                "dimension": "speaking",
                "source": "conversation",
                "source_id": str(conversation_id),
                "score": overall,
                "pronunciation_score": overall,
                "mastered": overall >= 85,
            })
        except Exception as exc:
            print(f"[finish] CEFR record skipped: {exc}")

    # Post-conversation grammar flagging (Phase 5): run lightweight grammar
    # checks on each user text turn and persist mistakes for targeted repair.
    grammar_scores: list[float] = []
    recast_prompts: list[dict] = []
    for turn in turns:
        if turn.get("role") != "user":
            continue
        user_text = (turn.get("text_el") or turn.get("heard") or "").strip()
        if not user_text:
            continue
        concept_tag = f"a1.grammar.conversation-{conversation_id}"
        try:
            flagged = flag_grammar_errors(user_text, turn_id=turn["id"], concept_tag=concept_tag)
        except Exception as exc:
            print(f"[finish] grammar flagging skipped for turn {turn['id']}: {exc}")
            flagged = []
        recast_prompts.extend(build_recast_prompts(flagged, turn=turn))
        for m in flagged:
            try:
                record_mistake(
                    user_id="default",
                    attempt_id=None,
                    concept_tag=m.get("concept_tag") or concept_tag,
                    dimension=m.get("dimension") or "grammar",
                    error_type=m["error_type"],
                    expected_form=m.get("expected_form") or "",
                    actual_form=m.get("actual_form") or user_text,
                    phoneme=m.get("phoneme") or "",
                    severity=m.get("severity") or 0.5,
                )
            except Exception as exc:
                print(f"[finish] mistake record skipped: {exc}")
            grammar_scores.append(max(0.0, 50.0 - (float(m.get("severity") or 0.5) * 30)))

    # Record a grammar-dimension attempt so conversation grammar practice counts.
    if grammar_scores:
        try:
            avg_grammar = round(sum(grammar_scores) / len(grammar_scores), 1)
            curriculum_record_attempt({
                "concept_tag": f"a1.grammar.conversation-{conversation_id}",
                "concept_title": convo.get("scenario_title") or "Conversation",
                "level": "A1",
                "section_key": "grammar",
                "skill_type": "grammar",
                "dimension": "grammar",
                "source": "conversation",
                "source_id": str(conversation_id),
                "score": avg_grammar,
                "grammar_score": avg_grammar,
                "mastered": avg_grammar >= 85,
            })
        except Exception as exc:
            print(f"[finish] grammar CEFR record skipped: {exc}")

    # Record a vocabulary-dimension attempt (active vocab demonstrated in chat).
    vocab_turns = [t for t in turns if t.get("role") == "user" and (t.get("text_el") or t.get("heard"))]
    if vocab_turns:
        try:
            curriculum_record_attempt({
                "concept_tag": f"a1.vocabulary.conversation-{conversation_id}",
                "concept_title": convo.get("scenario_title") or "Conversation",
                "level": "A1",
                "section_key": "vocabulary",
                "skill_type": "vocabulary",
                "dimension": "vocabulary",
                "source": "conversation",
                "source_id": str(conversation_id),
                "score": 75.0,
                "mastered": False,
            })
        except Exception as exc:
            print(f"[finish] vocabulary CEFR record skipped: {exc}")

    rep["recast_prompts"] = recast_prompts[:6]
    finished = finish_conversation(conversation_id, overall, rep)

    # Write the Obsidian artifacts (report + running learner profile).
    report_path = None
    try:
        report_path = write_conversation_report(finished, rep)
        update_learner_profile(get_progress_stats(), list_conversations(limit=50))
    except Exception as exc:
        print(f"[finish] Obsidian write failed: {exc}")

    finished["obsidian_path"] = report_path
    return finished


@app.get("/api/conversation/history")
async def conversation_history():
    return list_conversations(limit=20)


@app.post("/api/profile/generate")
async def profile_generate():
    """(Re)build the aggregate Learner Profile note in Obsidian."""
    from pipeline.obsidian import update_learner_profile
    path = update_learner_profile(get_progress_stats(), list_conversations(limit=50))
    return {"status": "ok", "obsidian_path": path}


@app.get("/api/conversation/{conversation_id}")
async def conversation_get(conversation_id: int):
    convo = get_conversation(conversation_id)
    if not convo:
        raise HTTPException(404, "Conversation not found")
    return convo


# ──────────────────────────────────────────────
# Settings
# ──────────────────────────────────────────────

@app.get("/api/settings")
async def get_settings():
    return {
        "llm_provider": settings.llm_provider,
        "llm_timeout_seconds": settings.llm_timeout_seconds,
        "lm_studio_url": settings.lm_studio_url,
        "lm_studio_model": settings.lm_studio_model,
        "deepseek_base_url": settings.deepseek_base_url,
        "deepseek_model": settings.deepseek_model,
        "deepseek_reasoning_effort": settings.deepseek_reasoning_effort,
        "deepseek_thinking": settings.deepseek_thinking,
        "deepseek_model_fast": settings.deepseek_model_fast,
        "deepseek_model_reasoning": settings.deepseek_model_reasoning,
        "deepseek_default_model": settings.deepseek_default_model,
        "deepseek_default_reasoning_effort": settings.deepseek_default_reasoning_effort,
        "deepseek_max_reasoning_effort": settings.deepseek_max_reasoning_effort,
        "deepseek_thinking_default": settings.deepseek_thinking_default,
        "deepseek_fast_thinking": settings.deepseek_fast_thinking,
        "deepseek_api_key_configured": bool(settings.deepseek_api_key),
        "debug_llm_routing_enabled": settings.debug_llm_routing_enabled,
        "whisper_model_size": settings.whisper_model_size,
        "kokoro_voice": settings.kokoro_voice,
        "piper_model_path": settings.piper_model_path,
        "piper_config_path": settings.piper_config_path,
    }


@app.patch("/api/settings")
async def update_settings(payload: dict = Body(...)):
    if "llm_provider" in payload:
        provider = str(payload["llm_provider"]).strip().lower()
        if provider not in {"lm_studio", "deepseek"}:
            raise HTTPException(400, "llm_provider must be 'lm_studio' or 'deepseek'")
        settings.llm_provider = provider
    if "llm_timeout_seconds" in payload:
        settings.llm_timeout_seconds = max(5, min(int(payload["llm_timeout_seconds"]), 120))
    if "lm_studio_url" in payload:
        settings.lm_studio_url = payload["lm_studio_url"]
    if "lm_studio_model" in payload:
        settings.lm_studio_model = payload["lm_studio_model"]
    if "deepseek_base_url" in payload:
        settings.deepseek_base_url = payload["deepseek_base_url"]
    if "deepseek_model" in payload:
        settings.deepseek_model = payload["deepseek_model"]
    if "deepseek_reasoning_effort" in payload:
        settings.deepseek_reasoning_effort = payload["deepseek_reasoning_effort"]
    if "deepseek_thinking" in payload:
        settings.deepseek_thinking = payload["deepseek_thinking"]
    if "deepseek_model_fast" in payload:
        settings.deepseek_model_fast = payload["deepseek_model_fast"]
    if "deepseek_model_reasoning" in payload:
        settings.deepseek_model_reasoning = payload["deepseek_model_reasoning"]
    if "deepseek_default_model" in payload:
        settings.deepseek_default_model = payload["deepseek_default_model"]
    if "deepseek_default_reasoning_effort" in payload:
        settings.deepseek_default_reasoning_effort = payload["deepseek_default_reasoning_effort"]
    if "deepseek_max_reasoning_effort" in payload:
        settings.deepseek_max_reasoning_effort = payload["deepseek_max_reasoning_effort"]
    if "deepseek_thinking_default" in payload:
        settings.deepseek_thinking_default = payload["deepseek_thinking_default"]
    if "deepseek_fast_thinking" in payload:
        settings.deepseek_fast_thinking = payload["deepseek_fast_thinking"]
    if "debug_llm_routing_enabled" in payload:
        settings.debug_llm_routing_enabled = bool(payload["debug_llm_routing_enabled"])
    if "whisper_model_size" in payload:
        settings.whisper_model_size = payload["whisper_model_size"]
    if "kokoro_voice" in payload:
        settings.kokoro_voice = payload["kokoro_voice"]
    if "piper_model_path" in payload:
        settings.piper_model_path = payload["piper_model_path"]
    if "piper_config_path" in payload:
        settings.piper_config_path = payload["piper_config_path"]
    return {"status": "updated"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
