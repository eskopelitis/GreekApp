"""The /api/tts disk cache: synthesize once, serve from disk forever after."""
from fastapi.testclient import TestClient

import main
import pipeline.speaker as speaker


def _patch_speaker(monkeypatch, counter):
    def fake_synth(text, engine=None, slow=False):
        counter["calls"] += 1
        return b"RIFF....fake-wav-bytes"

    monkeypatch.setattr(speaker, "text_to_audio_bytes", fake_synth)
    monkeypatch.setattr(speaker, "normalize_tts_text", lambda t: (t or "").strip())
    monkeypatch.setattr(speaker, "audio_duration_seconds", lambda b: 0.5)


def test_tts_cache_miss_then_hit(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "TTS_CACHE_DIR", tmp_path)
    counter = {"calls": 0}
    _patch_speaker(monkeypatch, counter)
    client = TestClient(main.app)

    # First request: synthesizes once and writes the clip to disk.
    r1 = client.post("/api/tts", json={"text": "καλημέρα"})
    assert r1.status_code == 200
    assert r1.headers["X-TTS-Cache"] == "miss"
    assert counter["calls"] == 1
    assert len(list(tmp_path.glob("*.wav"))) == 1

    # Second identical request: served from disk, no new synthesis.
    r2 = client.post("/api/tts", json={"text": "καλημέρα"})
    assert r2.status_code == 200
    assert r2.headers["X-TTS-Cache"] == "hit"
    assert r2.headers["X-TTS-Provider"] == "cache"
    assert counter["calls"] == 1  # unchanged
    assert r2.content == r1.content


def test_tts_cache_distinguishes_slow_and_text(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "TTS_CACHE_DIR", tmp_path)
    counter = {"calls": 0}
    _patch_speaker(monkeypatch, counter)
    client = TestClient(main.app)

    client.post("/api/tts", json={"text": "γεια"})
    client.post("/api/tts", json={"text": "γεια", "slow": True})   # different audio
    client.post("/api/tts", json={"text": "ευχαριστώ"})            # different word
    # Three distinct cache entries, three synthesis calls.
    assert counter["calls"] == 3
    assert len(list(tmp_path.glob("*.wav"))) == 3

    # Repeats of any of them are now hits.
    r = client.post("/api/tts", json={"text": "γεια"})
    assert r.headers["X-TTS-Cache"] == "hit"
    assert counter["calls"] == 3
