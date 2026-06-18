import math

import requests

from config import settings

_model = None
_server_ok = None  # cached reachability of the external whisper server


def _confidence_from(words, seg_logprobs) -> float | None:
    """Derive a 0..1 ASR confidence from word probabilities (preferred) or, as a
    fallback, the mean segment average-log-prob. Returns None when unknown."""
    probs = [w.get("probability") for w in (words or [])
             if isinstance(w.get("probability"), (int, float))]
    if probs:
        return round(float(sum(probs) / len(probs)), 3)
    if seg_logprobs:
        avg = sum(seg_logprobs) / len(seg_logprobs)
        return round(float(min(1.0, max(0.0, math.exp(avg)))), 3)
    return None


def _get_model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(
            settings.whisper_model_size,
            device=settings.whisper_device,
            compute_type="int8",
            cpu_threads=settings.whisper_cpu_threads,
        )
    return _model


def _server_reachable() -> bool:
    """Cheap, cached health check for the optional external (DirectML) server."""
    global _server_ok
    if not settings.whisper_server_url:
        return False
    if _server_ok is not None:
        return _server_ok
    try:
        r = requests.get(settings.whisper_server_url.rstrip("/") + "/health", timeout=1.5)
        payload = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
        ok = r.status_code < 500 and payload.get("status") != "error"
        # Cache success, but do not cache failure: this lets the user start the
        # DirectML sidecar after the backend without having to restart FastAPI.
        _server_ok = True if ok else None
        return ok
    except Exception:
        return False


def _transcribe_via_server(audio_path: str, language: str, initial_prompt: str) -> dict | None:
    """Send the WAV to the external GPU whisper server. Returns None on failure."""
    try:
        url = settings.whisper_server_url.rstrip("/") + "/inference"
        with open(audio_path, "rb") as f:
            files = {"audio": ("audio.wav", f, "audio/wav")}
            data = {"language": language or "el", "initial_prompt": initial_prompt or ""}
            r = requests.post(url, files=files, data=data, timeout=60)
        r.raise_for_status()
        payload = r.json()
        words = payload.get("words", [])
        confidence = _confidence_from(words, [])
        if confidence is None:
            confidence = payload.get("language_probability")
        return {
            "transcript": (payload.get("transcript") or "").strip(),
            "words": words,
            "language": payload.get("language", language),
            "language_probability": payload.get("language_probability", 0.0),
            "confidence": confidence,
            "no_speech_prob": payload.get("no_speech_prob"),
            "engine": "dml-server",
        }
    except Exception as exc:
        print(f"[transcriber] external server failed, falling back to CPU: {exc}")
        return None


def transcribe(audio_path: str, language: str = "el", initial_prompt: str | None = None,
               fast: bool = False) -> dict:
    """
    Transcribe audio. Returns transcript text + word-level timestamps.

    language: 'el' for Greek, or 'auto' for auto-detect.
    initial_prompt: optional Greek context to bias decoding toward natural spelling.
    fast: greedy decode (beam_size=1, no word timestamps) for low-latency turns.
    Routes to the external GPU server when WHISPER_SERVER_URL is set + reachable.
    """
    if _server_reachable():
        result = _transcribe_via_server(audio_path, language, initial_prompt or "")
        if result is not None:
            return result

    try:
        model = _get_model()
        lang = language if language != "auto" else None
        segments, info = model.transcribe(
            audio_path,
            language=lang,
            initial_prompt=initial_prompt or None,
            word_timestamps=not fast,
            vad_filter=True,
            beam_size=1 if fast else 5,
            condition_on_previous_text=False,
            no_speech_threshold=0.6,
            temperature=0.0,
        )

        words = []
        full_text = ""
        seg_logprobs = []
        no_speech_prob = 0.0
        for segment in segments:
            full_text += segment.text
            avg_lp = getattr(segment, "avg_logprob", None)
            if avg_lp is not None:
                seg_logprobs.append(avg_lp)
            no_speech_prob = max(no_speech_prob, getattr(segment, "no_speech_prob", 0.0) or 0.0)
            if segment.words:
                for word in segment.words:
                    words.append({
                        "word": word.word.strip(),
                        "start": word.start,
                        "end": word.end,
                        "probability": word.probability,
                    })

        return {
            "transcript": full_text.strip(),
            "words": words,
            "language": info.language,
            "language_probability": info.language_probability,
            "confidence": _confidence_from(words, seg_logprobs),
            "no_speech_prob": round(float(no_speech_prob), 3),
            "engine": "faster-whisper-cpu",
        }
    except Exception as e:
        return {
            "transcript": "",
            "words": [],
            "language": language,
            "language_probability": 0.0,
            "error": str(e),
        }
