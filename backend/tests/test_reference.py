"""Unit tests for reference-phoneme extraction.

Reference phonemes now come from the bundled espeak-ng (via phonemizer) first,
with the espeak-ng CLI as a fallback. The CLI path is still a subprocess, so we
fake `subprocess.run` to test its parsing/cleaning logic deterministically. To
exercise that fallback we stub out the bundled-espeak path with an empty result.
"""
import subprocess
from types import SimpleNamespace

import pytest

from pipeline import reference
from pipeline.espeak_setup import configure_espeak


def _fake_run(stdout):
    def runner(*args, **kwargs):
        return SimpleNamespace(stdout=stdout, stderr="", returncode=0)
    return runner


@pytest.fixture
def force_cli_fallback(monkeypatch):
    """Make the bundled-espeak path return nothing so the CLI path runs."""
    monkeypatch.setattr(reference, "greek_phonemes", lambda *a, **k: [])
    monkeypatch.setattr(reference, "greek_phoneme_string", lambda *a, **k: "")


# ── Bundled espeak (primary path) ────────────────────────────────────────────

def test_bundled_espeak_phonemizes_greek():
    if not configure_espeak():
        pytest.skip("bundled espeak-ng not available")
    phonemes = reference.get_reference_phonemes("Καλημέρα")
    assert phonemes == ["k", "a", "l", "i", "m", "e", "r", "a"]


# ── CLI fallback parsing ─────────────────────────────────────────────────────

def test_parses_basic_phonemes(force_cli_fallback, monkeypatch):
    monkeypatch.setattr(reference.subprocess, "run", _fake_run("k a l i"))
    assert reference.get_reference_phonemes("καλι") == ["k", "a", "l", "i"]


def test_strips_stress_markers(force_cli_fallback, monkeypatch):
    monkeypatch.setattr(reference.subprocess, "run", _fake_run("kaˈli mˈera"))
    phonemes = reference.get_reference_phonemes("word")
    joined = "".join(phonemes)
    assert "ˈ" not in joined
    assert "ˌ" not in joined
    assert "'" not in joined
    assert phonemes  # non-empty


def test_collapses_newlines_and_whitespace(force_cli_fallback, monkeypatch):
    monkeypatch.setattr(reference.subprocess, "run", _fake_run("k a\n l   i\n"))
    assert reference.get_reference_phonemes("word") == ["k", "a", "l", "i"]


def test_empty_output_returns_empty_list(force_cli_fallback, monkeypatch):
    monkeypatch.setattr(reference.subprocess, "run", _fake_run("   \n  "))
    assert reference.get_reference_phonemes("word") == []


def test_espeak_not_installed_returns_empty_list(force_cli_fallback, monkeypatch):
    def missing(*args, **kwargs):
        raise FileNotFoundError("espeak-ng not on PATH")

    monkeypatch.setattr(reference.subprocess, "run", missing)
    assert reference.get_reference_phonemes("word") == []


def test_generic_error_returns_empty_list(force_cli_fallback, monkeypatch):
    def boom(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="espeak-ng", timeout=10)

    monkeypatch.setattr(reference.subprocess, "run", boom)
    assert reference.get_reference_phonemes("word") == []


def test_get_ipa_string_handles_error(force_cli_fallback, monkeypatch):
    def boom(*args, **kwargs):
        raise FileNotFoundError()

    monkeypatch.setattr(reference.subprocess, "run", boom)
    assert reference.get_ipa_string("word") == ""
