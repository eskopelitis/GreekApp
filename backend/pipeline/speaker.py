import atexit
import hashlib
import json
import os
import re
import requests
import shutil
import subprocess
import tempfile
import threading
import time
import unicodedata
import wave
from io import BytesIO

import numpy as np
from config import settings

_pipeline = None
_GREEK_RE = re.compile(r"[Ͱ-Ͽἀ-῿]")
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f]")
_ZERO_WIDTH_RE = re.compile("[​‌‍﻿]")
# Leading YAML frontmatter block (e.g. an Obsidian note pasted by mistake).
_FRONTMATTER_RE = re.compile(r"\A\s*---\s*\n.*?\n---\s*\n", re.DOTALL)
# Markdown link / image: keep the visible label, drop the URL.
_MD_LINK_RE = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
# Inline markdown emphasis / code markers that must never be spoken.
_MD_MARKERS_RE = re.compile(r"(\*\*|\*|__|_|~~|`+)")
# Leading block markers per line: headings, blockquotes, list bullets.
_MD_BLOCK_RE = re.compile(r"^\s{0,3}(?:#{1,6}\s+|>\s+|[-*+]\s+|\d+\.\s+)", re.MULTILINE)
# Keep sentence-final punctuation so Piper produces natural prosody/pauses,
# but collapse the Greek ano teleia (· / ·) and repeated marks that
# create long artifacts in the low-quality voice.
_PIPER_PUNCT_RE = re.compile(r"[··]+")
_PHONEME_RE = re.compile(r"Converting\s+(\d+)\s+phoneme\(s\)\s+to ids:\s*(.*)")

# Native inference parameters for the el_GR-rapunzelina voices. These match
# the values the models were exported with (see the .onnx.json config). Driving
# the voice far away from these (the old code used length_scale 0.2-0.45) is
# what made "Hear Reference" sound like rushed noise instead of clean speech.
_PIPER_NOISE_SCALE = 0.667
_PIPER_NOISE_W = 0.8
_PIPER_LENGTH_SCALE = 1.0          # natural speaking rate
_PIPER_LENGTH_SCALE_SLOW = 1.55    # learner / "slow replay" rate
_PIPER_SAMPLE_RATE_LOW = 16000
_PIPER_SAMPLE_RATE_MEDIUM = 22050


def _piper_model_info() -> tuple[str, str, int] | None:
    """Resolve the best available Piper model (medium > low).
    Returns (model_path, config_path, sample_rate) or None if no model found."""
    medium_model = settings.piper_model_medium_path
    medium_config = settings.piper_config_medium_path
    if os.path.exists(medium_model) and os.path.exists(medium_config):
        return medium_model, medium_config, _PIPER_SAMPLE_RATE_MEDIUM
    low_model = settings.piper_model_path
    low_config = settings.piper_config_path
    if os.path.exists(low_model) and os.path.exists(low_config):
        return low_model, low_config, _PIPER_SAMPLE_RATE_LOW
    return None

# In-memory cache of synthesized clips, keyed by (text, length_scale). Greek
# reference clips are tiny and frequently repeated, so caching makes replays
# instant and avoids re-spawning piper.exe.
_AUDIO_CACHE: dict[str, bytes] = {}
_CACHE_LOCK = threading.Lock()
_CACHE_LIMIT = 256


class PiperQualityError(RuntimeError):
    pass


def _log(msg: str) -> None:
    """Print diagnostics without ever crashing on a non-UTF-8 console.

    The backend may run under a cp1252 stdout (default on Windows), where
    printing Greek text raises UnicodeEncodeError. That exception used to
    propagate out of synthesis and break the /tts request, so all logging
    here goes through this guard.
    """
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode("ascii", "backslashreplace").decode("ascii"))


def _get_pipeline():
    global _pipeline
    if _pipeline is None:
        from kokoro import KPipeline
        _pipeline = KPipeline(lang_code='a')  # American English for feedback
    return _pipeline


def speak(text: str, voice: str = None, speed: float = None):
    """Speak text via Kokoro TTS through the default audio output."""
    import sounddevice as sd

    voice = voice or settings.kokoro_voice
    speed = speed or settings.kokoro_speed

    try:
        pipeline = _get_pipeline()
        generator = pipeline(text, voice=voice, speed=speed)
        for _, _, audio in generator:
            audio_array = np.array(audio)
            sd.play(audio_array, samplerate=24000)
            sd.wait()
    except ImportError:
        print("[speaker] Kokoro not installed. Install with: pip install kokoro sounddevice")
    except Exception as e:
        _log(f"[speaker] TTS error: {e}")


def get_tts_status() -> dict:
    """Report which local TTS engines are available."""
    piper_exe = shutil.which(settings.piper_executable)
    espeak_data_exists = os.path.isdir(settings.piper_espeak_data_path)
    model_info = _piper_model_info()
    if model_info:
        model_path, config_path, sample_rate = model_info
        model_quality = "medium" if sample_rate == _PIPER_SAMPLE_RATE_MEDIUM else "low"
    else:
        model_path = settings.piper_model_path
        config_path = settings.piper_config_path
        model_quality = "none"
    return {
        "supertonic": {
            "available": _supertonic_available(),
            "voice": settings.supertonic_voice,
            "python_exists": os.path.exists(settings.supertonic_python),
            "onnx_dir_exists": os.path.isdir(settings.supertonic_onnx_dir),
            "running": _supertonic_proc is not None and _supertonic_proc.poll() is None,
        },
        "camb": {
            "available": bool(settings.camb_api_key),
            "api_key_configured": bool(settings.camb_api_key),
            "base_url": settings.camb_base_url,
            "voice_id": settings.camb_voice_id,
            "language": settings.camb_language,
        },
        "chatterbox": {
            "available": _chatterbox_reachable(),
            "url": settings.chatterbox_url,
            "configured": bool(settings.chatterbox_url),
        },
        "piper": {
            "available": bool(
                piper_exe
                and model_info is not None
                and espeak_data_exists
            ),
            "executable": piper_exe,
            "model_path": model_path,
            "model_exists": os.path.exists(model_path),
            "config_path": config_path,
            "config_exists": os.path.exists(config_path),
            "espeak_data_path": settings.piper_espeak_data_path,
            "espeak_data_exists": espeak_data_exists,
            "model_quality": model_quality,
            "sample_rate": model_info[2] if model_info else 0,
        },
        "kokoro": {
            "available": _kokoro_importable(),
            "voice": settings.kokoro_voice,
        },
    }


def _kokoro_importable() -> bool:
    try:
        import kokoro  # noqa: F401
        return True
    except Exception:
        return False


def _looks_greek(text: str) -> bool:
    return bool(_GREEK_RE.search(text or ""))


def normalize_tts_text(text: str, language: str = "el") -> str:
    """Normalize user/curriculum text before it reaches TTS engines.

    Conservative on purpose — Greek correctness matters more than aggressive
    cleanup. We DO strip markdown/frontmatter/control noise so the voice never
    reads `**`, `#`, backticks, link URLs, or pasted note frontmatter aloud, but
    we never touch Greek letters, their accents (tonos/dialytika), final sigma
    (ς), or the sentence punctuation that gives natural prosody.
    """
    text = unicodedata.normalize("NFC", text or "")
    # Drop a leading YAML frontmatter block, then markdown syntax. Order matters:
    # links before emphasis (so the URL goes), markers before block prefixes.
    text = _FRONTMATTER_RE.sub("", text)
    text = _MD_LINK_RE.sub(r"\1", text)
    text = _MD_MARKERS_RE.sub("", text)
    text = _MD_BLOCK_RE.sub("", text)
    text = _ZERO_WIDTH_RE.sub("", text)
    text = _CONTROL_RE.sub(" ", text)
    text = re.sub(r"\s+", " ", text).strip()

    if language == "el":
        # Replace the Greek ano teleia / middle dot with a plain comma-pause so
        # the low voice keeps clean prosody instead of stretching artifacts.
        text = _PIPER_PUNCT_RE.sub(",", text)
        # Collapse repeated punctuation ("!!!" -> "!") which can make the low
        # voice produce long trailing artifacts, but keep single sentence marks
        # so prosody stays natural.
        text = re.sub(r"([.!?;:,])\1+", r"\1", text)
        text = re.sub(r"\s+", " ", text).strip()

    return text


_GREEK_LETTER_RE = re.compile(r"[Α-Ωα-ωΆ-Ώά-ώ]")
_GREEK_WORD_RE = re.compile(r"[Α-Ωα-ωΆ-Ώά-ώ]+")


def _trim_silence(
    audio_bytes: bytes,
    text: str = "",
    length_scale: float = 1.0,
    phoneme_count: int | None = None,
    pad_ms: int = 80,
) -> bytes:
    """Trim a 16-bit mono WAV down to just the spoken content.

    The low Piper voice frequently appends 1-6 seconds of low-level, *stochastic*
    "babble" artifacts after short words (a clean "γεια" can run ~3.8s, "όχι"
    ~8s). That trailing junk is the main thing that sounds like random noise on
    short prompts. Because the babble is random per synthesis, there is not
    always a clean silence gap after the word, so we combine three signals:

      * onset      — first clearly-voiced window;
      * gap cut    — first sustained pause after a guard window (so the first
                     word is never clipped), which handles longer phrases;
      * length cap — a generous bound from the letter count, which removes
                     runaway babble when no gap exists.

    For short prompts we also apply a phoneme-count cap. Piper's low Greek
    voice often keeps generating voiced nonsense after a valid one-word
    synthesis, so silence detection alone is not enough; the cap keeps the
    target word and drops the wandering tail.
    """
    try:
        with wave.open(BytesIO(audio_bytes), "rb") as wf:
            if wf.getsampwidth() != 2 or wf.getnchannels() != 1:
                return audio_bytes
            sample_rate = wf.getframerate()
            pcm = wf.readframes(wf.getnframes())
    except Exception:
        return audio_bytes

    samples = np.frombuffer(pcm, dtype="<i2").astype(np.float64)
    if samples.size == 0:
        return audio_bytes

    hop = max(1, int(sample_rate * 0.025))   # 25 ms hop
    smooth = max(hop, int(sample_rate * 0.075))  # 75 ms smoothing window
    n_win = (samples.size - smooth) // hop
    if n_win <= 1:
        return audio_bytes
    env = np.array([
        np.sqrt(np.mean(samples[i * hop:i * hop + smooth] ** 2))
        for i in range(n_win)
    ])
    peak = float(env.max())
    if peak <= 0:
        return audio_bytes

    # Use the energy peak from the first ~450 ms of audio as the onset
    # threshold reference. The Piper rapunzelina-low model frequently
    # appends babble artifacts that are louder than the actual word; using
    # the global peak as the threshold causes onset to be detected inside the
    # artifact rather than at the start of the word, so you hear only noise.
    # If the early window is nearly silent (long preamble), fall back to the
    # global peak so onset detection still works.
    early_n = max(1, min(n_win, int(sample_rate * 0.45 / hop)))
    early_peak = float(env[:early_n].max())
    ref_peak = early_peak if early_peak > peak * 0.08 else peak

    speech = env > ref_peak * 0.12   # clearly voiced (onset reference)
    silent = env < peak * 0.08       # a pause (global peak for silence gate)
    if not speech.any():
        return audio_bytes

    onset = int(np.argmax(speech))
    strong = np.where(env > peak * 0.20)[0]
    last_strong = int(strong[-1]) if strong.size else onset

    # First sustained pause, but only allowed after a guard so a short first
    # word is never cut off mid-utterance.
    guard = onset + int(0.35 * sample_rate / hop)
    gap_windows = max(1, int(0.150 * sample_rate / hop))
    end_win = n_win
    seen = False
    run = 0
    for i in range(onset, n_win):
        if speech[i]:
            seen = True
        if seen and silent[i] and i >= guard:
            run += 1
            if run >= gap_windows:
                end_win = i - run + 1
                break
        else:
            run = 0

    # Cap scales with the speaking rate so slow mode is not clipped to the
    # normal-rate length.
    words = _GREEK_WORD_RE.findall(text)
    letters = sum(len(word) for word in words)
    cap_seconds = (letters * 0.16 + 0.5) * max(0.5, length_scale)
    short_prompt = 0 < letters <= 12 and len(words) <= 2
    if short_prompt and phoneme_count and phoneme_count > 0:
        phoneme_cap = (phoneme_count * 0.085 + 0.42) * max(0.5, length_scale)
        cap_seconds = min(cap_seconds, phoneme_cap)
    cap_win = onset + int(cap_seconds * sample_rate / hop)

    end_win = min(max(end_win, last_strong + 1), cap_win)
    end_win = max(end_win, onset + int(0.3 * sample_rate / hop))

    pad = int(pad_ms / 25)
    start = max(0, onset - pad) * hop
    end = min(samples.size, (end_win + pad) * hop)
    if end <= start:
        return audio_bytes
    trimmed = samples[start:end].astype("<i2")

    buf = BytesIO()
    with wave.open(buf, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(sample_rate)
        out.writeframes(trimmed.tobytes())
    return buf.getvalue()


def audio_duration_seconds(audio_bytes: bytes) -> float:
    """Best-effort WAV duration in seconds (0.0 if not a readable WAV).

    Used only for non-sensitive debug headers on /api/tts; never raises.
    """
    try:
        with wave.open(BytesIO(audio_bytes), "rb") as wf:
            rate = wf.getframerate()
            return wf.getnframes() / rate if rate else 0.0
    except Exception:
        return 0.0


def _parse_piper_debug(stderr: str) -> tuple[int, str]:
    matches = _PHONEME_RE.findall(stderr or "")
    if not matches:
        return 0, ""
    total = sum(int(count) for count, _ in matches)
    phonemes = " ".join(phonemes.strip() for _, phonemes in matches if phonemes.strip())
    return total, phonemes


def _inspect_wav(audio_bytes: bytes) -> dict:
    try:
        with wave.open(BytesIO(audio_bytes), "rb") as wf:
            sample_rate = wf.getframerate()
            channels = wf.getnchannels()
            sample_width = wf.getsampwidth()
            frames = wf.getnframes()
            pcm = wf.readframes(frames)
    except Exception as exc:
        raise PiperQualityError(f"invalid wav: {exc}") from exc

    if sample_width != 2:
        raise PiperQualityError(f"unsupported sample width: {sample_width}")

    samples = np.frombuffer(pcm, dtype="<i2")
    if channels > 1 and samples.size:
        samples = samples.reshape(-1, channels).mean(axis=1)

    duration = frames / sample_rate if sample_rate else 0
    if samples.size == 0:
        rms = 0.0
        peak = 0
    else:
        as_float = samples.astype(np.float64)
        rms = float(np.sqrt(np.mean(as_float * as_float)))
        peak = int(np.max(np.abs(samples)))

    return {
        "sample_rate": sample_rate,
        "channels": channels,
        "frames": frames,
        "duration": duration,
        "rms": rms,
        "peak": peak,
    }


def _validate_piper_audio(audio_bytes: bytes, text: str, phoneme_count: int,
                          model_sample_rate: int = _PIPER_SAMPLE_RATE_LOW) -> dict:
    """Sanity-check synthesized audio.

    This is intentionally lenient: its only job is to catch genuinely broken
    output (empty/silent clips or wrong format) so we can fall back. It must
    NOT reject correct natural-rate speech, which is what the old aggressive
    duration bounds did.
    """
    if not audio_bytes.startswith(b"RIFF"):
        raise PiperQualityError("wav does not start with RIFF")
    if phoneme_count <= 0:
        raise PiperQualityError("piper produced zero phonemes")

    info = _inspect_wav(audio_bytes)
    if info["sample_rate"] != model_sample_rate:
        raise PiperQualityError(f"unexpected sample rate: {info['sample_rate']}")
    # At the natural length scale, expect at least ~45ms of audio per phoneme.
    min_duration = max(0.2, phoneme_count * 0.045)
    if info["duration"] < min_duration:
        raise PiperQualityError(
            f"audio too short: {info['duration']:.2f}s < {min_duration:.2f}s"
        )
    if info["rms"] < 80:
        raise PiperQualityError(f"audio is too quiet: rms={info['rms']:.1f}")
    if info["peak"] < 1500:
        raise PiperQualityError(f"audio has almost no signal: peak={info['peak']}")

    return info


def _run_piper_once(text: str, length_scale: float) -> tuple[bytes, dict]:
    status = get_tts_status()["piper"]
    model_info = _piper_model_info()
    if not model_info:
        raise PiperQualityError("no Piper model available")
    model_path, config_path, sample_rate = model_info
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        output_path = tmp.name

    try:
        completed = subprocess.run(
            [
                status["executable"],
                "--model", model_path,
                "--config", config_path,
                "--espeak_data", settings.piper_espeak_data_path,
                "--length_scale", str(length_scale),
                "--noise_scale", str(_PIPER_NOISE_SCALE),
                "--noise_w", str(_PIPER_NOISE_W),
                "--sentence_silence", "0.25",
                "--output_file", output_path,
                "--debug",
            ],
            input=text + "\n",
            text=True,
            encoding="utf-8",
            capture_output=True,
            timeout=45,
            check=True,
        )
        with open(output_path, "rb") as f:
            audio_bytes = f.read()

        phoneme_count, phonemes = _parse_piper_debug(completed.stderr)
        info = _validate_piper_audio(audio_bytes, text, phoneme_count, sample_rate)
        info.update({
            "phoneme_count": phoneme_count,
            "phonemes": phonemes,
            "length_scale": length_scale,
            "sample_rate": sample_rate,
            "model_quality": "medium" if sample_rate == _PIPER_SAMPLE_RATE_MEDIUM else "low",
        })
        info.update({
            "phoneme_count": phoneme_count,
            "phonemes": phonemes,
            "length_scale": length_scale,
        })
        return audio_bytes, info
    finally:
        try:
            os.unlink(output_path)
        except Exception:
            pass


def _cache_get(key: str) -> bytes | None:
    with _CACHE_LOCK:
        return _AUDIO_CACHE.get(key)


def _cache_put(key: str, value: bytes) -> None:
    with _CACHE_LOCK:
        if len(_AUDIO_CACHE) >= _CACHE_LIMIT:
            # Drop an arbitrary oldest-ish entry; clips are cheap to regenerate.
            _AUDIO_CACHE.pop(next(iter(_AUDIO_CACHE)), None)
        _AUDIO_CACHE[key] = value


def _camb_normalize_wav(audio_bytes: bytes, slow: bool = False) -> bytes:
    """Transcode Camb output (FLAC or WAV) to browser-friendly 16-bit PCM WAV.

    Camb's /tts-result is labelled audio/flac (sometimes already a RIFF/WAV
    container). We always run it through ffmpeg so the browser gets a clean
    PCM WAV, and apply a pitch-preserving time-stretch for slow mode.
    """
    with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as src:
        src.write(audio_bytes)
        src_path = src.name
    out_path = src_path + ".wav"
    try:
        cmd = ["ffmpeg", "-y", "-i", src_path]
        if slow:
            cmd += ["-filter:a", "atempo=0.65"]  # ~35% slower, pitch preserved
        cmd += ["-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", out_path]
        proc = subprocess.run(cmd, capture_output=True, timeout=30)
        if proc.returncode == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 44:
            with open(out_path, "rb") as f:
                return f.read()
    except Exception as exc:
        _log(f"[speaker] Camb ffmpeg normalize failed: {exc}")
    finally:
        for p in (src_path, out_path):
            try:
                os.unlink(p)
            except Exception:
                pass
    # Fall back to the raw bytes if they were already a usable WAV.
    return audio_bytes if audio_bytes.startswith(b"RIFF") else b""


def _camb_request(text: str) -> bytes:
    """Run Camb.AI's async TTS job and return the raw result bytes.

    Flow: POST /tts -> {task_id}; poll GET /tts/{task_id} until SUCCESS to get
    a run_id; GET /tts-result/{run_id} for the audio. This is the multilingual
    endpoint that supports Greek (language id 32); the mars-pro /tts-stream
    endpoint does NOT support Greek.
    """
    base = settings.camb_base_url.rstrip("/")
    headers = {"x-api-key": settings.camb_api_key}
    json_headers = {**headers, "Content-Type": "application/json"}

    resp = requests.post(
        f"{base}/tts",
        headers=json_headers,
        json={
            "text": text,
            "voice_id": settings.camb_voice_id,
            "language": settings.camb_language,
        },
        timeout=30,
    )
    resp.raise_for_status()
    task_id = resp.json().get("task_id")
    if not task_id:
        raise RuntimeError(f"camb /tts returned no task_id: {resp.text[:200]}")

    deadline = time.time() + max(15, settings.camb_timeout_seconds)
    run_id = None
    while time.time() < deadline:
        status = requests.get(f"{base}/tts/{task_id}", headers=headers, timeout=30).json()
        state = (status.get("status") or "").upper()
        if state == "SUCCESS":
            run_id = status.get("run_id")
            break
        if state in ("FAILED", "ERROR", "PAYMENT_REQUIRED", "TIMEOUT"):
            raise RuntimeError(f"camb tts job {state}: {status}")
        time.sleep(max(0.1, settings.camb_poll_seconds))
    if not run_id:
        raise TimeoutError("camb tts job did not finish in time")

    result = requests.get(f"{base}/tts-result/{run_id}", headers=headers, timeout=60)
    result.raise_for_status()
    if len(result.content) < 1000:
        raise RuntimeError(f"camb result too small: {len(result.content)} bytes")
    return result.content


def camb_text_to_audio_bytes(text: str, slow: bool = False) -> bytes:
    """Generate clean Greek reference audio through Camb.AI (async /tts)."""
    if not settings.camb_api_key:
        return b""

    normalized = normalize_tts_text(text, language="el")
    if not normalized or not _looks_greek(normalized):
        return b""

    cache_key = (
        f"camb|{settings.camb_voice_id}|{settings.camb_language}|{int(slow)}|{normalized}"
    )
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    try:
        raw = _camb_request(normalized)
        wav = _camb_normalize_wav(raw, slow=slow)
        if not wav:
            raise RuntimeError("camb produced no usable audio")
        _inspect_wav(wav)  # validate container
        _cache_put(cache_key, wav)
        return wav
    except Exception as exc:
        _log(f"[speaker] Camb TTS failed: {exc}")
        return b""


def _chatterbox_reachable() -> bool:
    """Cheap reachability check for an optional local Chatterbox server."""
    if not settings.chatterbox_url:
        return False
    try:
        base = settings.chatterbox_url.rstrip("/")
        r = requests.get(base + "/health", timeout=1.5)
        if r.status_code < 500:
            return True
    except Exception:
        pass
    try:
        # Some servers expose only the root or /docs.
        r = requests.get(settings.chatterbox_url.rstrip("/"), timeout=1.5)
        return r.status_code < 500
    except Exception:
        return False


def chatterbox_text_to_audio_bytes(text: str, slow: bool = False) -> bytes:
    """Greek TTS via an optional local Chatterbox server (free, local).

    Posts to an OpenAI-compatible `/v1/audio/speech` endpoint (e.g.
    devnen/Chatterbox-TTS-Server). Disabled unless `CHATTERBOX_URL` is set.
    """
    if not settings.chatterbox_url:
        return b""
    normalized = normalize_tts_text(text, language="el")
    if not normalized or not _looks_greek(normalized):
        return b""

    cache_key = f"chatterbox|{settings.chatterbox_voice}|{int(slow)}|{normalized}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    base = settings.chatterbox_url.rstrip("/")
    payload = {
        "model": "chatterbox",
        "input": normalized,
        "language_id": "el",
        "response_format": "wav",
    }
    if settings.chatterbox_voice:
        payload["voice"] = settings.chatterbox_voice
    try:
        resp = requests.post(f"{base}/v1/audio/speech", json=payload, timeout=60)
        resp.raise_for_status()
        raw = resp.content
        if len(raw) < 1000:
            raise RuntimeError(f"chatterbox result too small: {len(raw)} bytes")
        wav = _camb_normalize_wav(raw, slow=slow)  # transcode to clean PCM WAV
        if not wav:
            raise RuntimeError("chatterbox produced no usable audio")
        _inspect_wav(wav)
        _cache_put(cache_key, wav)
        return wav
    except Exception as exc:
        _log(f"[speaker] Chatterbox TTS failed: {exc}")
        return b""


# ── Supertonic: persistent local ONNX worker ────────────────────────────────
# A single long-lived child process (in tools/supertonic/py/.venv) loads the
# models once and answers one synthesis request at a time over stdin/stdout.
# The lock serializes requests (the worker is single-threaded); any failure
# kills the worker so the next call respawns it, and returns b"" so the engine
# chain falls back to Camb → Piper.
_SUPERTONIC_LOCK = threading.Lock()
_supertonic_proc = None


def _supertonic_available() -> bool:
    return (
        os.path.exists(settings.supertonic_python)
        and os.path.exists(settings.supertonic_worker)
        and os.path.isdir(settings.supertonic_onnx_dir)
        and os.path.isdir(settings.supertonic_style_dir)
    )


def _kill_supertonic() -> None:
    global _supertonic_proc
    proc = _supertonic_proc
    _supertonic_proc = None
    if proc is not None:
        for fn in (proc.stdin and proc.stdin.close, proc.kill):
            try:
                if fn:
                    fn()
            except Exception:
                pass


def _get_supertonic_proc():
    """Return a ready worker process, spawning it on first use. Caller holds
    _SUPERTONIC_LOCK. Returns None if Supertonic is unavailable or fails to
    start within the configured timeout."""
    global _supertonic_proc
    if _supertonic_proc is not None and _supertonic_proc.poll() is None:
        return _supertonic_proc
    _supertonic_proc = None
    if not _supertonic_available():
        return None

    proc = subprocess.Popen(
        [
            settings.supertonic_python,
            settings.supertonic_worker,
            "--onnx-dir", settings.supertonic_onnx_dir,
            "--style-dir", settings.supertonic_style_dir,
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,   # discard load chatter; avoids pipe deadlock
        cwd=os.path.dirname(settings.supertonic_worker),
        text=True,
        encoding="utf-8",
        bufsize=1,
    )

    deadline = time.time() + max(15, settings.supertonic_startup_timeout)
    while time.time() < deadline:
        line = proc.stdout.readline()
        if not line:
            if proc.poll() is not None:
                break   # worker died during load
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        if msg.get("event") == "ready":
            _supertonic_proc = proc
            atexit.register(_kill_supertonic)
            _log("[speaker] Supertonic worker ready")
            return proc

    try:
        proc.kill()
    except Exception:
        pass
    _log("[speaker] Supertonic worker failed to start")
    return None


def supertonic_text_to_audio_bytes(text: str, slow: bool = False) -> bytes:
    """Greek reference audio from the local Supertonic ONNX voice (offline)."""
    if not _supertonic_available():
        return b""

    normalized = normalize_tts_text(text, language="el")
    if not normalized or not _looks_greek(normalized):
        return b""

    voice = settings.supertonic_voice
    steps = settings.supertonic_steps
    speed = settings.supertonic_speed_slow if slow else settings.supertonic_speed
    cache_key = f"supertonic|{voice}|{steps}|{speed:.2f}|{normalized}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    with _SUPERTONIC_LOCK:
        # Another thread may have synthesized the same clip while we waited.
        cached = _cache_get(cache_key)
        if cached is not None:
            return cached

        proc = _get_supertonic_proc()
        if proc is None:
            return b""

        out_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                out_path = tmp.name
            req = {"text": normalized, "voice": voice, "steps": steps,
                   "speed": speed, "out": out_path}
            proc.stdin.write(json.dumps(req) + "\n")
            proc.stdin.flush()

            line = proc.stdout.readline()
            if not line:
                raise PiperQualityError("supertonic worker closed the pipe")
            resp = json.loads(line)
            if not resp.get("ok"):
                raise PiperQualityError(resp.get("error", "supertonic synthesis failed"))

            with open(resp["path"], "rb") as f:
                audio = f.read()
            if not audio.startswith(b"RIFF"):
                raise PiperQualityError("supertonic produced non-WAV output")

            _cache_put(cache_key, audio)
            _log(f"[speaker] Supertonic OK: text={normalized!r} dur={resp.get('dur')}")
            return audio
        except Exception as exc:
            _log(f"[speaker] Supertonic TTS failed: {exc}")
            _kill_supertonic()   # force a clean respawn on the next call
            return b""
        finally:
            if out_path:
                try:
                    os.unlink(out_path)
                except Exception:
                    pass


def piper_text_to_audio_bytes(text: str, slow: bool = False) -> bytes:
    """Generate WAV bytes with the local Piper Greek voice at its natural rate.

    A small set of length-scale candidates is tried around the native value so
    that a single occasional bad synthesis (silence/clipping) is recovered from
    without ever speeding the voice up into unintelligible territory.
    """
    status = get_tts_status()["piper"]
    if not status["available"]:
        _log(f"[speaker] Piper unavailable: {status}")
        return b""

    normalized = normalize_tts_text(text, language="el")
    if not normalized or not _looks_greek(normalized):
        print("[speaker] Piper rejected non-Greek/empty text.")
        return b""

    base = _PIPER_LENGTH_SCALE_SLOW if slow else _PIPER_LENGTH_SCALE
    model_info = _piper_model_info()
    sr = str(model_info[2]) if model_info else "0"
    cache_key = f"{sr}|{base:.2f}|{normalized}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    # Candidates stay at or slightly slower than natural — never faster.
    candidates = [base, base * 1.15, base * 1.3]

    last_error = None
    for length_scale in candidates:
        try:
            scale = round(length_scale, 3)
            audio_bytes, info = _run_piper_once(normalized, scale)
            _log(f"[speaker] Piper OK: text={normalized!r} info={info}")
            audio_bytes = _trim_silence(
                audio_bytes,
                normalized,
                scale,
                phoneme_count=info.get("phoneme_count"),
            )
            _cache_put(cache_key, audio_bytes)
            return audio_bytes
        except Exception as e:
            last_error = e
            print(
                f"[speaker] Piper candidate rejected: text={normalized!r} "
                f"scale={length_scale:.3f} error={e}"
            )

    _log(f"[speaker] Piper TTS failed quality checks: {last_error}")
    return b""


def text_to_audio_bytes(
    text: str,
    voice: str = None,
    speed: float = None,
    engine: str = None,
    slow: bool = False,
) -> bytes:
    """
    Convert text to audio bytes for streaming to the browser.
    Returns WAV bytes.
    """
    import io
    import wave

    engine = (engine or "").lower()
    is_greek = _looks_greek(text)

    if engine == "supertonic":
        return supertonic_text_to_audio_bytes(text, slow=slow)

    if engine == "chatterbox":
        return chatterbox_text_to_audio_bytes(text, slow=slow)

    if engine == "camb":
        return camb_text_to_audio_bytes(text, slow=slow)

    if engine == "piper":
        piper_audio = piper_text_to_audio_bytes(text, slow=slow)
        if piper_audio:
            return piper_audio
        return b""

    if is_greek and engine != "kokoro":
        camb_audio = camb_text_to_audio_bytes(text, slow=slow)
        if camb_audio:
            return camb_audio
        piper_audio = piper_text_to_audio_bytes(text, slow=slow)
        if piper_audio:
            return piper_audio
        return b""

    voice = voice or settings.kokoro_voice
    speed = speed or settings.kokoro_speed
    if slow:
        speed = min(speed, 0.7)

    try:
        pipeline = _get_pipeline()
        audio_chunks = []
        generator = pipeline(text, voice=voice, speed=speed)
        for _, _, audio in generator:
            audio_chunks.append(np.array(audio))

        if not audio_chunks:
            return b""

        combined = np.concatenate(audio_chunks)
        combined_int16 = (combined * 32767).astype(np.int16)

        buf = io.BytesIO()
        with wave.open(buf, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(combined_int16.tobytes())

        return buf.getvalue()

    except ImportError:
        return b""
    except Exception as e:
        _log(f"[speaker] text_to_audio_bytes error: {e}")
        return b""


_ENGINE_FUNCS = {
    "supertonic": supertonic_text_to_audio_bytes,
    "chatterbox": chatterbox_text_to_audio_bytes,
    "camb": camb_text_to_audio_bytes,
    "piper": piper_text_to_audio_bytes,
}


def synthesize_for(text: str, purpose: str = "reference", slow: bool = False) -> tuple[bytes, str]:
    """Synthesize Greek audio following the engine order for a given purpose.

    purpose='conversation' favours low latency / token conservation
    (Chatterbox → Camb → Piper by default); purpose='reference' favours the most
    natural voice (Camb → Piper). Returns (wav_bytes, engine_used).
    """
    if purpose == "conversation":
        order = settings.conversation_tts_order
    else:
        order = settings.reference_tts_order
    for name in order:
        name = (name or "").strip().lower()
        fn = _ENGINE_FUNCS.get(name)
        if not fn:
            continue
        audio = fn(text, slow=slow)
        if audio:
            return audio, name
    return b"", ""
