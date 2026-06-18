"""Verify the Greek reference voice actually says each word correctly.

For each word it synthesizes audio via the configured engine (Camb.AI by
default), transcribes the result back with Whisper, and compares — so we can
*see* whether the spoken audio matches the target instead of guessing.

Usage:
    venv/Scripts/python.exe tools_verify_tts.py            # sample of curriculum
    venv/Scripts/python.exe tools_verify_tts.py γεια σου   # specific words
"""
import json
import os
import sys
import tempfile
import unicodedata

from config import settings
from pipeline.speaker import camb_text_to_audio_bytes, piper_text_to_audio_bytes

_whisper = None


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return "".join(c for c in s if c.isalnum() or c.isspace()).strip()


def _match(heard: str, target: str) -> bool:
    h, t = _norm(heard), _norm(target)
    return bool(h and t and (t in h or h in t))


def _transcribe(wav_bytes: bytes) -> str:
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel
        _whisper = WhisperModel(settings.whisper_model_size, device="cpu", compute_type="int8")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(wav_bytes)
        path = f.name
    try:
        segs, _ = _whisper.transcribe(path, language="el", vad_filter=True)
        return "".join(s.text for s in segs).strip()
    finally:
        try:
            os.unlink(path)
        except Exception:
            pass


def _sample_words(limit: int = 25) -> list[str]:
    with open(settings.data_path, encoding="utf-8") as f:
        data = json.load(f)
    words: list[str] = []
    for cat in data.get("vocabulary", {}).values():
        for item in cat:
            g = item.get("greek")
            if g:
                words.append(g)
    for p in data.get("phrases", []):
        g = p.get("greek")
        if g:
            words.append(g)
    return words[:limit]


def main(argv: list[str]) -> int:
    words = argv or _sample_words()
    engine = os.getenv("VERIFY_ENGINE", "camb")
    synth = camb_text_to_audio_bytes if engine == "camb" else piper_text_to_audio_bytes

    ok = bad = empty = 0
    print(f"Verifying {len(words)} item(s) via engine={engine!r}\n")
    for w in words:
        audio = synth(w)
        if not audio:
            print(f"  [NO AUDIO] {w!r}")
            empty += 1
            continue
        heard = _transcribe(audio)
        good = _match(heard, w)
        ok += good
        bad += not good
        flag = "OK " if good else "MISMATCH"
        try:
            print(f"  [{flag}] {w!r:30} heard={heard!r}")
        except UnicodeEncodeError:
            print(f"  [{flag}] {w.encode('ascii','backslashreplace').decode()} "
                  f"heard={heard.encode('ascii','backslashreplace').decode()}")

    print(f"\nResult: {ok} correct, {bad} mismatched, {empty} no-audio "
          f"out of {len(words)}")
    return 0 if bad == 0 and empty == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
