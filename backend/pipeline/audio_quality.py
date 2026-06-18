"""Pre-scoring audio-quality checks for the Pronunciation Lab.

Catches microphone problems (too quiet, clipped, too short, mostly silence)
*before* the expensive Wav2Vec2 + GOP scoring runs, so a recording glitch never
produces an unfairly low pronunciation score or pollutes the curriculum attempt
ledger. Pure stdlib + numpy — no extra dependencies, and no ``audioop`` (removed
in Python 3.13+).
"""
from __future__ import annotations

import os
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

# Thresholds tuned for laptop mics at 16 kHz mono. Deliberately conservative:
# only *block* on clearly unusable audio so a quiet-but-valid speaker is never
# turned away, and downgrade everything else to a non-blocking warning.
_MIN_DURATION_S = 0.35       # anything shorter is a fumble, not a word
_MIN_SPEECH_S = 0.18         # need at least this much non-silence to score
_MIN_SPEECH_RATIO = 0.08     # ...and it can't be a single stray click
_NO_SIGNAL_DBFS = -45.0      # peak below this => mic muted / not picking up
_TOO_QUIET_DBFS = -38.0      # speech RMS below this => too quiet to score fairly
_CLIP_RATIO_WARN = 0.02      # >2% of samples at full scale => clipping warning
_SILENCE_FRAME_DBFS = -50.0  # per-frame energy below this counts as silence
_FULL_SCALE = 32768.0


def _dbfs(amplitude: float) -> float:
    """Convert a linear PCM16 amplitude (0..32768) to dBFS, guarding log(0)."""
    if amplitude <= 1e-9:
        return -120.0
    return float(20.0 * np.log10(amplitude / _FULL_SCALE))


def _read_pcm16_mono(path):
    """Read a PCM16 WAV into a mono float32 array plus its sample rate."""
    with wave.open(str(path), "rb") as wf:
        n_channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        framerate = wf.getframerate()
        frames = wf.readframes(wf.getnframes())
    if sampwidth != 2:
        raise ValueError(f"unexpected sample width {sampwidth} (expected PCM16)")
    data = np.frombuffer(frames, dtype=np.int16).astype(np.float32)
    if n_channels > 1:
        data = data.reshape(-1, n_channels).mean(axis=1)
    return data, framerate


def read_wav_mono(path):
    """Public reader: a PCM16 WAV -> (mono float32 PCM16-range array, sample rate).

    Shared by the prosody (stress) and shadowing modules so they all read audio
    the same way. Raises on non-PCM16 input.
    """
    return _read_pcm16_mono(path)


def assess_samples(samples: "np.ndarray", framerate: int) -> dict:
    """Compute quality metrics + a verdict from a mono float32 PCM16-range array.

    Returns a dict with ``ok`` (safe to score), ``blocking`` (ask for a retry
    instead of scoring), ``issue``, a user-facing ``message``, optional
    ``warnings``, and the raw ``metrics``.
    """
    samples = np.asarray(samples, dtype=np.float32)
    n = int(samples.size)
    duration_s = n / float(framerate) if framerate else 0.0
    if n == 0 or duration_s <= 0:
        return {
            "ok": False, "blocking": True, "issue": "empty", "warnings": [],
            "message": "I didn't get any audio. Check your microphone and try again.",
            "metrics": {"duration_s": 0.0},
        }

    abs_samples = np.abs(samples)
    peak = float(abs_samples.max())
    rms = float(np.sqrt(np.mean(np.square(samples))))
    clip_ratio = float(np.mean(abs_samples >= 32760.0))

    # Frame-based speech detection: 25 ms frames above the silence floor.
    frame_len = max(1, int(0.025 * framerate))
    n_frames = max(1, n // frame_len)
    trimmed = samples[: n_frames * frame_len].reshape(n_frames, frame_len)
    frame_rms = np.sqrt(np.mean(np.square(trimmed), axis=1))
    frame_dbfs = np.where(frame_rms > 1e-9, 20.0 * np.log10(frame_rms / _FULL_SCALE), -120.0)
    speech_mask = frame_dbfs > _SILENCE_FRAME_DBFS
    speech_frames = int(np.sum(speech_mask))
    speech_s = speech_frames * frame_len / float(framerate)
    speech_ratio = speech_frames / float(n_frames)
    speech_rms = float(np.sqrt(np.mean(np.square(trimmed[speech_mask])))) if speech_frames else 0.0

    metrics = {
        "duration_s": round(duration_s, 3),
        "speech_s": round(speech_s, 3),
        "speech_ratio": round(speech_ratio, 3),
        "peak_dbfs": round(_dbfs(peak), 1),
        "rms_dbfs": round(_dbfs(rms), 1),
        "speech_rms_dbfs": round(_dbfs(speech_rms), 1),
        "clip_ratio": round(clip_ratio, 4),
    }

    # Blocking issues: clearly unusable for scoring -> ask for a retry.
    if duration_s < _MIN_DURATION_S:
        return _verdict(False, True, "too_short",
                        "That was too short to score. Hold the button, say the whole word, then stop.", metrics)
    if _dbfs(peak) < _NO_SIGNAL_DBFS:
        return _verdict(False, True, "no_signal",
                        "Your mic was almost silent. Move closer and make sure it isn't muted, then try again.", metrics)
    if speech_s < _MIN_SPEECH_S or speech_ratio < _MIN_SPEECH_RATIO:
        return _verdict(False, True, "mostly_silence",
                        "I mostly heard silence. Wait for the recording to start, then speak right away.", metrics)
    if speech_frames and _dbfs(speech_rms) < _TOO_QUIET_DBFS:
        return _verdict(False, True, "too_quiet",
                        "Your voice was too quiet to score fairly. Move closer to the mic and try again.", metrics)

    # Non-blocking warnings: still score, but tell the user.
    warnings = []
    message = ""
    if clip_ratio > _CLIP_RATIO_WARN:
        warnings.append("clipping")
        message = "Your mic was clipping (too loud). Back off a little for a cleaner read."
    return {"ok": True, "blocking": False, "issue": warnings[0] if warnings else "ok",
            "warnings": warnings, "message": message, "metrics": metrics}


def _verdict(ok, blocking, issue, message, metrics):
    return {"ok": ok, "blocking": blocking, "issue": issue, "warnings": [],
            "message": message, "metrics": metrics}


def assess_wav_path(path) -> dict:
    """Assess an already-decoded PCM16 WAV file. Fails open if unreadable."""
    try:
        samples, framerate = _read_pcm16_mono(path)
    except Exception as exc:
        return {"ok": True, "blocking": False, "issue": "unreadable", "warnings": [],
                "message": "", "metrics": {"error": str(exc)}}
    return assess_samples(samples, framerate)


def assess_upload(audio_bytes: bytes, filename: str) -> dict:
    """Decode the *raw* upload (no loudness normalization) and assess it.

    We deliberately bypass the highpass/loudnorm filter used for recognition,
    because loudnorm would boost a genuinely-too-quiet recording and hide the
    very problem we're trying to catch. Fails open if ffmpeg can't decode.
    """
    suffix = Path(filename or "rec.webm").suffix or ".webm"
    src = dst = None
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tf:
            tf.write(audio_bytes)
            src = tf.name
        dst = src + ".probe.wav"
        proc = subprocess.run(
            ["ffmpeg", "-y", "-i", src, "-ar", "16000", "-ac", "1",
             "-c:a", "pcm_s16le", dst],
            capture_output=True, timeout=20,
        )
        if proc.returncode != 0 or not os.path.exists(dst) or os.path.getsize(dst) <= 44:
            return {"ok": True, "blocking": False, "issue": "unreadable", "warnings": [],
                    "message": "", "metrics": {}}
        return assess_wav_path(dst)
    except Exception as exc:
        return {"ok": True, "blocking": False, "issue": "unreadable", "warnings": [],
                "message": "", "metrics": {"error": str(exc)}}
    finally:
        for p in (src, dst):
            if p and os.path.exists(p):
                try:
                    os.unlink(p)
                except Exception:
                    pass


def feedback_confidence_label(asr_confidence, heard_match, score) -> str:
    """Coarse trust label combining ASR confidence, target match, and score.

    Used to soften feedback when we may have misheard, so the app never sounds
    falsely certain. Returns ``"low"`` | ``"medium"`` | ``"high"``.
    """
    try:
        conf = float(asr_confidence)
    except (TypeError, ValueError):
        conf = None
    try:
        sc = float(score)
    except (TypeError, ValueError):
        sc = 0.0

    if conf is not None and conf < 0.45:
        return "low"
    if heard_match is False and sc < 60:
        return "low"
    if conf is not None and conf < 0.70:
        return "medium"
    if heard_match is False:
        return "medium"
    return "high"
