"""Tests for the pre-scoring audio-quality gate and the feedback-confidence
label. These cover the pure, deterministic logic (no ffmpeg or model needed)."""
import numpy as np

from pipeline.audio_quality import assess_samples, feedback_confidence_label

SR = 16000


def _tone(seconds, dbfs, freq=220.0, sr=SR):
    """A sine wave at a target peak level (dBFS) for `seconds`."""
    amp = 32768.0 * (10.0 ** (dbfs / 20.0))
    t = np.arange(int(seconds * sr), dtype=np.float32) / sr
    return (amp * np.sin(2 * np.pi * freq * t)).astype(np.float32)


def test_normal_recording_is_ok():
    v = assess_samples(_tone(1.0, dbfs=-10.0), SR)
    assert v["ok"] is True
    assert v["blocking"] is False
    assert v["issue"] == "ok"
    assert not v["warnings"]


def test_too_short_is_blocked():
    v = assess_samples(_tone(0.2, dbfs=-10.0), SR)
    assert v["blocking"] is True
    assert v["issue"] == "too_short"
    assert v["message"]


def test_no_signal_is_blocked():
    # Peak well below the no-signal floor (-45 dBFS) => mic effectively silent.
    v = assess_samples(_tone(1.0, dbfs=-55.0), SR)
    assert v["blocking"] is True
    assert v["issue"] == "no_signal"


def test_too_quiet_is_blocked():
    # Peak above the no-signal floor but speech RMS below the too-quiet floor.
    v = assess_samples(_tone(1.0, dbfs=-40.0), SR)
    assert v["blocking"] is True
    assert v["issue"] == "too_quiet"


def test_mostly_silence_is_blocked():
    # 1s of near-silence with only a brief 0.1s blip of real speech.
    sig = _tone(1.0, dbfs=-60.0)
    sig[: int(0.1 * SR)] = _tone(0.1, dbfs=-10.0)
    v = assess_samples(sig, SR)
    assert v["blocking"] is True
    assert v["issue"] == "mostly_silence"


def test_clipping_warns_but_still_scores():
    clipped = np.full(int(1.0 * SR), 32767.0, dtype=np.float32)
    v = assess_samples(clipped, SR)
    assert v["ok"] is True
    assert v["blocking"] is False
    assert "clipping" in v["warnings"]
    assert v["message"]


def test_empty_is_blocked():
    v = assess_samples(np.zeros(0, dtype=np.float32), SR)
    assert v["blocking"] is True
    assert v["issue"] == "empty"


def test_confidence_label_high_when_confident_and_matched():
    assert feedback_confidence_label(0.92, True, 88) == "high"


def test_confidence_label_low_when_asr_unsure():
    assert feedback_confidence_label(0.30, True, 80) == "low"


def test_confidence_label_low_on_mismatch_and_poor_score():
    assert feedback_confidence_label(0.80, False, 40) == "low"


def test_confidence_label_medium_on_mismatch_with_ok_score():
    assert feedback_confidence_label(0.80, False, 75) == "medium"


def test_confidence_label_medium_when_confidence_middling():
    assert feedback_confidence_label(0.6, True, 80) == "medium"


def test_confidence_label_handles_missing_confidence():
    # No ASR confidence available, clean match -> default to high.
    assert feedback_confidence_label(None, True, 80) == "high"
    # No ASR confidence, mismatch -> medium.
    assert feedback_confidence_label(None, False, 80) == "medium"
