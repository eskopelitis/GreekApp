import re
import subprocess

from config import settings
from pipeline.espeak_setup import greek_phoneme_string, greek_phonemes


def get_reference_phonemes(word: str, language: str = "el") -> list:
    """
    Get reference IPA phonemes for a word.

    Primary path: the bundled espeak-ng (via phonemizer) — no system install
    required. Falls back to an `espeak-ng` binary on PATH if one exists.
    Returns a list of phoneme strings.
    """
    if not word or not word.strip():
        return []

    # Bundled espeak via phonemizer (works for Greek out of the box).
    if language == "el":
        phonemes = greek_phonemes(word, with_stress=False)
        if phonemes:
            return phonemes

    # Fallback: espeak-ng CLI if the user has it installed system-wide.
    try:
        result = subprocess.run(
            ["espeak-ng", "-v", language, "--ipa=3", "-q", "--", word],
            capture_output=True,
            text=True,
            timeout=10,
        )
        output = result.stdout.strip().replace("\n", " ")
        phonemes = re.findall(r"[^\s'ˈˌ,]+", output)
        return [p for p in phonemes if p]
    except FileNotFoundError:
        print("[reference] No bundled or system espeak available.")
        return []
    except Exception as e:
        print(f"[reference] Error: {e}")
        return []


def get_ipa_string(word: str, language: str = "el") -> str:
    """Get the full IPA string for a word (with stress marks), for display."""
    if not word or not word.strip():
        return ""
    if language == "el":
        s = greek_phoneme_string(word, with_stress=True)
        if s:
            return s
    try:
        result = subprocess.run(
            ["espeak-ng", "-v", language, "--ipa", "-q", "--", word],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result.stdout.strip().replace("\n", " ")
    except Exception:
        return ""
