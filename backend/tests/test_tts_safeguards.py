"""TTS correctness safeguards: text normalization, cache keying, provider
fallback, debug-duration helper, and the conversation reply's speakable field."""
import io
import wave

from pipeline import speaker
from pipeline import conversation
from config import settings


def _wav_bytes(seconds=0.5, sample_rate=24000):
    frames = int(seconds * sample_rate)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x10\x10" * frames)
    return buf.getvalue()


# ── Normalization ───────────────────────────────────────────────────────────

def test_normalize_preserves_greek_accents_and_final_sigma():
    assert speaker.normalize_tts_text("Καλημέρα! Πώς είσαι;") == "Καλημέρα! Πώς είσαι;"
    # Final sigma must survive untouched.
    assert speaker.normalize_tts_text("ο φίλος μου") == "ο φίλος μου"


def test_normalize_strips_markdown_frontmatter_and_links():
    assert speaker.normalize_tts_text("**Καλημέρα** _φίλε_") == "Καλημέρα φίλε"
    assert speaker.normalize_tts_text("# Τίτλος") == "Τίτλος"
    assert speaker.normalize_tts_text("- ένα") == "ένα"
    assert speaker.normalize_tts_text("---\ntitle: x\n---\nΓεια σου") == "Γεια σου"
    assert speaker.normalize_tts_text("Δες [εδώ](http://example.com) το") == "Δες εδώ το"


def test_normalize_does_not_mangle_short_greek_words():
    for word in ["γεια", "όχι", "ναι", "νερό"]:
        assert speaker.normalize_tts_text(word) == word


def test_normalize_strips_control_and_zero_width():
    assert speaker.normalize_tts_text("Γεια\x00\x07 σου") == "Γεια σου"
    assert speaker.normalize_tts_text("Γεια​σου") == "Γειασου"


# ── Debug duration helper ────────────────────────────────────────────────────

def test_audio_duration_seconds_reads_wav_and_is_safe():
    dur = speaker.audio_duration_seconds(_wav_bytes(seconds=0.5))
    assert abs(dur - 0.5) < 0.02
    assert speaker.audio_duration_seconds(b"") == 0.0
    assert speaker.audio_duration_seconds(b"not a wav") == 0.0


# ── Provider selection / fallback ────────────────────────────────────────────

def test_synthesize_for_returns_provider_name(monkeypatch):
    # synthesize_for dispatches via the _ENGINE_FUNCS table (bound at import),
    # so we patch that table rather than the module-level names.
    monkeypatch.setattr(settings, "reference_tts_order", ["camb", "piper"])
    monkeypatch.setattr(speaker, "_ENGINE_FUNCS", {
        "camb": lambda text, slow=False: b"camb-wav",
        "piper": lambda text, slow=False: b"piper-wav",
    })
    audio, provider = speaker.synthesize_for("γεια", purpose="reference")
    assert audio == b"camb-wav"
    assert provider == "camb"


def test_synthesize_for_falls_back_when_camb_unavailable(monkeypatch):
    monkeypatch.setattr(settings, "reference_tts_order", ["camb", "piper"])
    monkeypatch.setattr(speaker, "_ENGINE_FUNCS", {
        "camb": lambda text, slow=False: b"",
        "piper": lambda text, slow=False: b"piper-wav",
    })
    audio, provider = speaker.synthesize_for("γεια", purpose="reference")
    assert audio == b"piper-wav"
    assert provider == "piper"


def test_conversation_synthesis_prefers_low_latency_piper(monkeypatch):
    calls = []
    monkeypatch.setattr(settings, "conversation_tts_order", ["piper", "camb"])
    monkeypatch.setattr(speaker, "_ENGINE_FUNCS", {
        "piper": lambda text, slow=False: calls.append("piper") or b"piper-wav",
        "camb": lambda text, slow=False: calls.append("camb") or b"camb-wav",
    })

    audio, provider = speaker.synthesize_for("γεια", purpose="conversation")

    assert audio == b"piper-wav"
    assert provider == "piper"
    assert calls == ["piper"]


# ── Camb sends the exact normalized text and caches per text ─────────────────

def test_camb_sends_normalized_text_and_cache_key_tracks_text(monkeypatch):
    speaker._AUDIO_CACHE.clear()
    sent = []

    def fake_request(text):
        sent.append(text)
        return b"raw-flac"

    monkeypatch.setattr(settings, "camb_api_key", "test-key")
    monkeypatch.setattr(speaker, "_camb_request", fake_request)
    monkeypatch.setattr(speaker, "_camb_normalize_wav", lambda raw, slow=False: _wav_bytes())

    # Markdown is stripped before it reaches the cloud TTS.
    out1 = speaker.camb_text_to_audio_bytes("**γεια**")
    assert out1.startswith(b"RIFF")
    assert sent == ["γεια"]

    # A repeat of the same word is served from cache (no second request).
    speaker.camb_text_to_audio_bytes("γεια")
    assert sent == ["γεια"]

    # A different word is a different cache key → a fresh request.
    speaker.camb_text_to_audio_bytes("όχι")
    assert sent == ["γεια", "όχι"]


def test_camb_failure_does_not_crash(monkeypatch):
    speaker._AUDIO_CACHE.clear()   # don't let an earlier test's cached clip mask the failure
    monkeypatch.setattr(settings, "camb_api_key", "test-key")
    monkeypatch.setattr(speaker, "_camb_request", lambda text: (_ for _ in ()).throw(RuntimeError("boom")))
    # Returns empty bytes (so the chain can fall back) rather than raising.
    assert speaker.camb_text_to_audio_bytes("γεια") == b""


# ── Supertonic (local, offline ONNX engine) ─────────────────────────────────

def test_reference_order_prefers_supertonic_then_cloud_fallback():
    # Offline-first: the local Supertonic voice is tried before the cloud Camb
    # voice, with Piper as the final local fallback.
    assert settings.reference_tts_order[0] == "supertonic"
    assert "camb" in settings.reference_tts_order
    assert "piper" in settings.reference_tts_order


def test_supertonic_registered_in_engine_table():
    assert speaker._ENGINE_FUNCS.get("supertonic") is speaker.supertonic_text_to_audio_bytes


def test_supertonic_returns_empty_when_unavailable(monkeypatch):
    # No worker/venv/models present → degrade to b"" (chain falls back to
    # Camb → Piper) rather than raising.
    monkeypatch.setattr(speaker, "_supertonic_available", lambda: False)
    assert speaker.supertonic_text_to_audio_bytes("γεια") == b""


def test_supertonic_rejects_non_greek_without_spawning(monkeypatch):
    # Non-Greek / empty input never reaches (or spawns) the worker.
    monkeypatch.setattr(speaker, "_supertonic_available", lambda: True)
    spawned = []
    monkeypatch.setattr(speaker, "_get_supertonic_proc", lambda: spawned.append(1))
    assert speaker.supertonic_text_to_audio_bytes("hello world") == b""
    assert speaker.supertonic_text_to_audio_bytes("") == b""
    assert spawned == []


# ── Conversation reply keeps a distinct, speakable Greek field ───────────────

def test_fallback_reply_has_distinct_speakable_greek_field():
    turns = [{"role": "user", "heard": "Πού είναι το αεροδρόμιο;"}]
    scenario = {"title": "Asking for Directions", "category": "travel"}
    reply = conversation._fallback_reply(turns, scenario)
    assert reply["text_el"]                       # speakable Greek present
    assert "text_en" in reply                     # English kept separate
    assert reply["text_el"] != reply["text_en"]   # never the same field
    # The speakable field is actually Greek.
    assert speaker._looks_greek(reply["text_el"])
