import sounddevice as sd
import numpy as np
import tempfile
import wave
import os
from config import settings


def record_audio(duration: int = None, filename: str = None) -> str:
    """Record audio from the default microphone. Returns path to WAV file."""
    duration = duration or settings.max_recording_seconds

    print(f"Recording for {duration} seconds...")
    audio = sd.rec(
        int(duration * settings.sample_rate),
        samplerate=settings.sample_rate,
        channels=1,
        dtype=np.int16
    )
    sd.wait()
    print("Recording complete.")

    if filename is None:
        tf = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        filename = tf.name
        tf.close()

    with wave.open(filename, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # int16 = 2 bytes
        wf.setframerate(settings.sample_rate)
        wf.writeframes(audio.tobytes())

    return filename


def save_audio_bytes(audio_bytes: bytes, filename: str = None) -> str:
    """Save raw audio bytes (from browser) to a temp WAV file."""
    if filename is None:
        tf = tempfile.NamedTemporaryFile(suffix=".webm", delete=False)
        filename = tf.name
        tf.close()

    with open(filename, 'wb') as f:
        f.write(audio_bytes)

    return filename
