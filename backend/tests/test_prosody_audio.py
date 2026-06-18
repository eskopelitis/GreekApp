"""Tests for audio (energy-based) stress detection and the stress-coach merge."""
import numpy as np

from pipeline.prosody import (
    detect_audio_stress,
    _compare_audio_stress,
    stress_coach,
    word_stress,
)

SR = 16000


def _burst(seconds, amp, freq=180.0, sr=SR):
    t = np.arange(int(seconds * sr), dtype=np.float32) / sr
    return (amp * 32768.0 * np.sin(2 * np.pi * freq * t)).astype(np.float32)


def _silence(seconds, sr=SR):
    return np.zeros(int(seconds * sr), dtype=np.float32)


def _three_syllables_middle_stressed():
    # burst - gap - LOUD/LONG burst - gap - burst
    return np.concatenate([
        _silence(0.1),
        _burst(0.15, 0.30),
        _silence(0.1),
        _burst(0.25, 0.60),   # loudest + longest => stressed nucleus
        _silence(0.1),
        _burst(0.15, 0.30),
        _silence(0.1),
    ])


def test_detect_audio_stress_finds_middle_nucleus():
    res = detect_audio_stress(_three_syllables_middle_stressed(), SR)
    assert res["detected"] is True
    assert res["syllable_count"] == 3
    assert res["stressed_index"] == 1
    assert 0.0 <= res["position_ratio"] <= 1.0
    assert 0.0 <= res["confidence"] <= 1.0


def test_detect_audio_stress_too_short_returns_not_detected():
    assert detect_audio_stress(_burst(0.01, 0.5), SR)["detected"] is False
    assert detect_audio_stress(np.zeros(0, dtype=np.float32), SR)["detected"] is False


def test_compare_audio_stress_match():
    ref = {"words": [word_stress("καλημέρα")]}  # stress on 3rd syllable (index 2)
    audio = {"detected": True, "syllable_count": 4, "stressed_index": 2, "position_ratio": 0.6}
    out = _compare_audio_stress(ref, audio)
    assert out["matches"] is True
    assert "matched" in out["message"].lower()


def test_compare_audio_stress_mismatch_names_target_syllable():
    ref = {"words": [word_stress("καλημέρα")]}  # index 2 -> "strong syllable is 3"
    audio = {"detected": True, "syllable_count": 4, "stressed_index": 0, "position_ratio": 0.0}
    out = _compare_audio_stress(ref, audio)
    assert out["matches"] is False
    assert "syllable" in out["message"].lower()
    assert "3" in out["message"]                       # names the correct syllable number
    assert "-" in out["message"]                        # rendered κα-λη-ΜΈ-ρα emphasis


def test_stress_coach_without_wav_is_backward_compatible():
    sc = stress_coach("καλημέρα", "καλημέρα")
    assert sc["audio_stress_detected"] is False
    assert sc["audio_stress"] is None
    assert sc["available"] is True
