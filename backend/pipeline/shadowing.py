"""Acoustic shadowing comparison.

"Shadowing" = repeat right after a native model, copying its *cadence*. Plain
phoneme (GOP) scoring can't see cadence, so this module compares the learner's
and reference's energy envelopes to score timing, rhythm, and pausing. Pure
numpy DSP — the only I/O is an ffmpeg decode helper. Deterministic and
unit-testable on synthetic signals.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np

_MAX_FRAMES = 400          # cap envelope length so DTW stays cheap
_VOICED_LEVEL = 0.15       # normalized envelope level counted as speech
_PAUSE_LEVEL = 0.20        # below this (normalized) is a pause


def energy_envelope(samples, sr: int, win: float = 0.025, hop: float = 0.010):
    """Per-frame RMS energy, min-max normalized to [0, 1]."""
    samples = np.asarray(samples, dtype=np.float32)
    if samples.size == 0 or sr <= 0:
        return np.zeros(0, dtype=np.float32)
    w = max(1, int(win * sr))
    h = max(1, int(hop * sr))
    n_frames = 1 + max(0, (samples.size - w) // h)
    env = np.empty(max(1, n_frames), dtype=np.float32)
    for i in range(n_frames):
        frame = samples[i * h: i * h + w]
        env[i] = float(np.sqrt(np.mean(np.square(frame)))) if frame.size else 0.0
    lo, hi = float(env.min()), float(env.max())
    if hi - lo < 1e-9:
        return np.zeros_like(env)
    return (env - lo) / (hi - lo)


def _decimate(env, max_frames: int = _MAX_FRAMES):
    if env.size <= max_frames:
        return env
    idx = np.linspace(0, env.size - 1, max_frames).astype(int)
    return env[idx]


def _resample(env, n: int):
    if env.size == 0:
        return np.zeros(n, dtype=np.float32)
    return np.interp(np.linspace(0.0, 1.0, n),
                     np.linspace(0.0, 1.0, env.size), env).astype(np.float32)


def _dtw_mean_cost(a, b) -> float:
    """Normalized DTW distance (mean local cost along the warp path), in [0, 1]
    for inputs in [0, 1]. 0 == identical shape/timing."""
    a = _decimate(np.asarray(a, dtype=np.float32))
    b = _decimate(np.asarray(b, dtype=np.float32))
    n, m = a.size, b.size
    if n == 0 or m == 0:
        return 1.0
    INF = float("inf")
    prev = np.full(m + 1, INF, dtype=np.float64)
    prev[0] = 0.0
    # Track path length to normalize the accumulated cost.
    for i in range(1, n + 1):
        cur = np.full(m + 1, INF, dtype=np.float64)
        ai = a[i - 1]
        for j in range(1, m + 1):
            cost = abs(ai - b[j - 1])
            cur[j] = cost + min(prev[j], cur[j - 1], prev[j - 1])
        prev = cur
    path_len = n + m  # upper bound on warp-path length
    return float(prev[m] / path_len)


def _pearson(a, b) -> float:
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    sa, sb = a.std(), b.std()
    if sa < 1e-9 or sb < 1e-9:
        # No variation in one signal: agreement is whether both are ~flat-equal.
        return 1.0 if (sa < 1e-9 and sb < 1e-9) else 0.0
    return float(np.corrcoef(a, b)[0, 1])


def _voiced_ratio(env) -> float:
    if env.size == 0:
        return 0.0
    return float(np.mean(env > _VOICED_LEVEL))


def compare_shadow(learner, ref, sr: int) -> dict:
    """Compare two recordings of (ideally) the same utterance.

    Returns timing/rhythm/pause sub-scores (0-100) and an overall ``shadow_score``.
    """
    le = energy_envelope(learner, sr)
    re_ = energy_envelope(ref, sr)
    if le.size < 3 or re_.size < 3:
        return {"shadow_score": 0, "timing_match": 0, "rhythm_match": 0,
                "pause_match": 0, "duration_ratio": 0.0, "ok": False}

    # Rhythm: correlation of time-normalized envelopes (cadence shape).
    n = 100
    le_r, re_r = _resample(le, n), _resample(re_, n)
    rhythm = max(0.0, _pearson(le_r, re_r)) * 100.0

    # Pause structure: do silences fall in the same places?
    le_pause = (le_r < _PAUSE_LEVEL)
    re_pause = (re_r < _PAUSE_LEVEL)
    pause = float(np.mean(le_pause == re_pause)) * 100.0

    # Timing: DTW shape distance on the raw envelopes (penalizes warping).
    mean_cost = _dtw_mean_cost(le, re_)
    timing = max(0.0, 1.0 - 2.0 * mean_cost) * 100.0

    # Duration agreement (how much of each clip is speech).
    lv, rv = _voiced_ratio(le) * le.size, _voiced_ratio(re_) * re_.size
    duration_ratio = (min(lv, rv) / max(lv, rv)) if max(lv, rv) > 0 else 0.0

    shadow = (0.35 * rhythm + 0.30 * timing + 0.20 * pause + 0.15 * duration_ratio * 100.0)
    return {
        "shadow_score": int(round(shadow)),
        "timing_match": int(round(timing)),
        "rhythm_match": int(round(rhythm)),
        "pause_match": int(round(pause)),
        "duration_ratio": round(duration_ratio, 3),
        "ok": True,
    }


def decode_to_samples(audio_bytes: bytes, filename: str = "audio", sr: int = 16000):
    """Decode arbitrary audio bytes to a mono float32 array at ``sr`` via ffmpeg.

    Returns ``(samples, sr)`` or ``(empty, sr)`` if decoding fails.
    """
    from pipeline.audio_quality import read_wav_mono

    suffix = Path(filename or "audio").suffix or ".bin"
    src = dst = None
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tf:
            tf.write(audio_bytes)
            src = tf.name
        dst = src + ".dec.wav"
        proc = subprocess.run(
            ["ffmpeg", "-y", "-i", src, "-ar", str(sr), "-ac", "1",
             "-c:a", "pcm_s16le", dst],
            capture_output=True, timeout=20,
        )
        if proc.returncode != 0 or not os.path.exists(dst) or os.path.getsize(dst) <= 44:
            return np.zeros(0, dtype=np.float32), sr
        samples, got_sr = read_wav_mono(dst)
        return samples, got_sr
    except Exception:
        return np.zeros(0, dtype=np.float32), sr
    finally:
        for p in (src, dst):
            if p and os.path.exists(p):
                try:
                    os.unlink(p)
                except Exception:
                    pass
