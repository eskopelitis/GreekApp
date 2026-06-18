"""Tests for the acoustic shadowing comparison (envelope DSP)."""
import numpy as np

from pipeline.shadowing import (
    energy_envelope,
    compare_shadow,
    _dtw_mean_cost,
    _pearson,
)

SR = 16000


def _bursty(freq=180.0, sr=SR):
    """A 3-burst utterance: speech-silence-speech-silence-speech."""
    def burst(seconds, amp):
        t = np.arange(int(seconds * sr), dtype=np.float32) / sr
        return (amp * 32768.0 * np.sin(2 * np.pi * freq * t)).astype(np.float32)
    sil = lambda s: np.zeros(int(s * sr), dtype=np.float32)
    return np.concatenate([burst(0.2, 0.5), sil(0.12), burst(0.3, 0.6), sil(0.12), burst(0.2, 0.4)])


def _steady(seconds=1.0, freq=180.0, sr=SR):
    t = np.arange(int(seconds * sr), dtype=np.float32) / sr
    return (0.5 * 32768.0 * np.sin(2 * np.pi * freq * t)).astype(np.float32)


def test_energy_envelope_is_normalized():
    env = energy_envelope(_bursty(), SR)
    assert env.size > 3
    assert env.min() >= 0.0 and env.max() <= 1.0 + 1e-6


def test_dtw_identical_is_zero():
    a = energy_envelope(_bursty(), SR)
    assert _dtw_mean_cost(a, a) < 1e-6


def test_pearson_handles_flat_signals():
    assert _pearson(np.zeros(10), np.zeros(10)) == 1.0
    assert _pearson(np.zeros(10), np.arange(10)) == 0.0


def test_compare_shadow_identical_scores_high():
    sig = _bursty()
    res = compare_shadow(sig, sig, SR)
    assert res["ok"] is True
    assert res["shadow_score"] >= 90
    assert res["rhythm_match"] >= 95
    assert res["timing_match"] >= 95
    assert res["pause_match"] >= 95


def test_compare_shadow_mismatched_cadence_scores_lower():
    same = compare_shadow(_bursty(), _bursty(), SR)["shadow_score"]
    diff = compare_shadow(_steady(), _bursty(), SR)["shadow_score"]
    assert diff < same


def test_compare_shadow_too_short_is_not_ok():
    res = compare_shadow(np.zeros(2, dtype=np.float32), np.zeros(2, dtype=np.float32), SR)
    assert res["ok"] is False
    assert res["shadow_score"] == 0
