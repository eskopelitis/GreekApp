import io
import math
import wave

from pipeline import speaker
from config import settings


def test_tts_status_reports_piper_model_config_and_espeak_data(monkeypatch):
    monkeypatch.setattr(settings, "piper_model_path", "voice.onnx")
    monkeypatch.setattr(settings, "piper_config_path", "voice.onnx.json")
    monkeypatch.setattr(settings, "piper_espeak_data_path", "espeak-ng-data")
    monkeypatch.setattr(speaker.shutil, "which", lambda exe: "piper.exe")
    monkeypatch.setattr(speaker.os.path, "exists", lambda path: path in {"voice.onnx", "voice.onnx.json"})
    monkeypatch.setattr(speaker.os.path, "isdir", lambda path: path == "espeak-ng-data")
    monkeypatch.setattr(speaker, "_kokoro_importable", lambda: False)

    status = speaker.get_tts_status()

    assert status["piper"]["available"] is True
    assert status["piper"]["model_exists"] is True
    assert status["piper"]["config_exists"] is True
    assert status["piper"]["espeak_data_exists"] is True
    assert status["kokoro"]["available"] is False


def test_greek_text_prefers_camb(monkeypatch):
    # Greek should use the high-quality Camb voice first.
    monkeypatch.setattr(speaker, "camb_text_to_audio_bytes", lambda text, slow=False: b"camb-wav")
    monkeypatch.setattr(speaker, "piper_text_to_audio_bytes", lambda text, slow=False: b"piper-wav")

    assert speaker.text_to_audio_bytes("γεια") == b"camb-wav"


def test_greek_falls_back_to_piper_when_camb_unavailable(monkeypatch):
    calls = []
    monkeypatch.setattr(speaker, "camb_text_to_audio_bytes", lambda text, slow=False: b"")
    monkeypatch.setattr(speaker, "piper_text_to_audio_bytes",
                        lambda text, slow=False: calls.append(text) or b"piper-wav")

    assert speaker.text_to_audio_bytes("γεια") == b"piper-wav"
    assert calls == ["γεια"]


def test_explicit_piper_does_not_fall_back(monkeypatch):
    monkeypatch.setattr(speaker, "piper_text_to_audio_bytes", lambda text, slow=False: b"")

    assert speaker.text_to_audio_bytes("γεια", engine="piper") == b""


def test_normalize_greek_tts_text_collapses_repeats_but_keeps_prosody():
    # Repeated punctuation is collapsed (it triggers long artifacts on the low
    # voice), but single sentence marks are kept so prosody stays natural.
    assert speaker.normalize_tts_text("  γεια!!!\n", language="el") == "γεια!"
    assert speaker.normalize_tts_text("όχι; καλημέρα.", language="el") == "όχι; καλημέρα."


def test_parse_piper_debug_extracts_phonemes():
    count, phonemes = speaker._parse_piper_debug("Converting 3 phoneme(s) to ids: jˈa\n")

    assert count == 3
    assert phonemes == "jˈa"


def test_parse_piper_debug_sums_multiple_sentences():
    stderr = (
        "Converting 18 phoneme(s) to ids: first sentence\n"
        "Converting 13 phoneme(s) to ids: second sentence\n"
    )

    count, phonemes = speaker._parse_piper_debug(stderr)

    assert count == 31
    assert phonemes == "first sentence second sentence"


def test_validate_piper_audio_rejects_zero_phonemes():
    try:
        speaker._validate_piper_audio(b"RIFFnot-a-real-wav", "γεια", 0)
    except speaker.PiperQualityError as exc:
        assert "zero phonemes" in str(exc)
    else:
        raise AssertionError("expected PiperQualityError")


def _tone_wav(seconds=3.0, sample_rate=16000):
    frames = int(seconds * sample_rate)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        samples = bytearray()
        for i in range(frames):
            sample = int(12000 * math.sin(2 * math.pi * 220 * i / sample_rate))
            samples.extend(sample.to_bytes(2, "little", signed=True))
        wf.writeframes(bytes(samples))
    return buf.getvalue()


def test_trim_silence_uses_phoneme_cap_for_short_words():
    trimmed = speaker._trim_silence(
        _tone_wav(seconds=3.0),
        "γεια",
        length_scale=1.0,
        phoneme_count=3,
    )

    info = speaker._inspect_wav(trimmed)

    assert 0.6 <= info["duration"] <= 1.0


def test_trim_silence_does_not_short_cap_full_conversation_line():
    trimmed = speaker._trim_silence(
        _tone_wav(seconds=7.0),
        "\u0395\u03bd\u03c4\u03ac\u03be\u03b5\u03b9, \u03c0\u03ad\u03bd\u03c4\u03b5 \u03c6\u03ad\u03c4\u03b5\u03c2. \u03a4\u03af\u03c0\u03bf\u03c4\u03b1 \u03ac\u03bb\u03bb\u03bf;",
        length_scale=1.0,
        phoneme_count=13,
    )

    info = speaker._inspect_wav(trimmed)

    assert 4.4 <= info["duration"] <= 5.2


def test_real_piper_geia_is_valid_when_installed():
    status = speaker.get_tts_status()["piper"]
    if not status["available"]:
        import pytest
        pytest.skip("Piper binary/voice files are not installed")

    audio = speaker.piper_text_to_audio_bytes("γεια")
    info = speaker._inspect_wav(audio)

    assert audio.startswith(b"RIFF")
    # Natural-rate, silence-trimmed clip for a short word.
    assert 0.3 <= info["duration"] <= 1.2
    assert info["rms"] > 120
