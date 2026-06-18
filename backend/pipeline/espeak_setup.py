"""Point the `phonemizer` / espeak backend at the espeak-ng library bundled
with this project (tools/piper/espeak-ng.dll + espeak-ng-data).

On Windows there is usually no system espeak-ng install and nothing on PATH,
but Piper ships a working espeak-ng.dll and its data. Wiring phonemizer to that
DLL lets both the Wav2Vec2 phoneme tokenizer and the reference phonemizer run
with zero extra system installs.
"""
import os

from config import settings

_configured: bool | None = None


def configure_espeak() -> bool:
    """Make the bundled espeak-ng usable by phonemizer. Idempotent.

    Returns True if an espeak library was located and registered.
    """
    global _configured
    if _configured is not None:
        return _configured

    dll = getattr(settings, "piper_espeak_dll", "")
    data = getattr(settings, "piper_espeak_data_path", "")

    if dll and os.path.exists(dll):
        # phonemizer reads these before it loads the backend.
        os.environ.setdefault("PHONEMIZER_ESPEAK_LIBRARY", dll)
    if data and os.path.isdir(data):
        os.environ.setdefault("ESPEAK_DATA_PATH", data)
        # espeak-ng also honours this for locating its data directory.
        os.environ.setdefault("PHONEMIZER_ESPEAK_PATH", os.path.dirname(dll) if dll else data)

    ok = False
    try:
        from phonemizer.backend.espeak.wrapper import EspeakWrapper

        if dll and os.path.exists(dll):
            try:
                EspeakWrapper.set_library(dll)
            except Exception:
                pass
        # Confirm the backend can actually initialise.
        from phonemizer.backend import EspeakBackend
        ok = EspeakBackend.is_available()
    except Exception:
        ok = False

    _configured = ok
    return ok


def greek_phonemes(text: str, with_stress: bool = False) -> list[str]:
    """Return espeak IPA phonemes for Greek `text` as a flat list.

    Uses the bundled espeak via phonemizer. Returns [] if unavailable.
    """
    if not text or not text.strip():
        return []
    if not configure_espeak():
        return []
    try:
        from phonemizer import phonemize

        out = phonemize(
            text,
            language="el",
            backend="espeak",
            with_stress=with_stress,
            language_switch="remove-flags",
            preserve_punctuation=False,
            njobs=1,
        )
        return _split_ipa(out, keep_stress=with_stress)
    except Exception as exc:  # pragma: no cover - defensive
        print(f"[espeak_setup] phonemize failed: {exc}")
        return []


def greek_phoneme_string(text: str, with_stress: bool = True) -> str:
    """Return the raw espeak IPA string for `text` (for display)."""
    if not text or not text.strip():
        return ""
    if not configure_espeak():
        return ""
    try:
        from phonemizer import phonemize

        return phonemize(
            text, language="el", backend="espeak",
            with_stress=with_stress, language_switch="remove-flags", njobs=1,
        ).strip()
    except Exception:
        return ""


def _split_ipa(ipa: str, keep_stress: bool = False) -> list[str]:
    """Split an espeak IPA string into individual phoneme symbols."""
    phonemes: list[str] = []
    for token in ipa.split():
        for ch in token:
            if ch in "ˈˌ" and not keep_stress:
                continue
            if ch in " \t\n":
                continue
            phonemes.append(ch)
    return [p for p in phonemes if p]
