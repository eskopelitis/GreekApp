from config import settings
from pipeline.espeak_setup import configure_espeak

_processor = None
_model = None


def _get_model():
    global _processor, _model
    if _processor is None:
        # The Wav2Vec2 *-espeak-cv-ft tokenizer phonemizes through espeak, so
        # the bundled espeak library must be registered before it loads.
        configure_espeak()
        from transformers import Wav2Vec2Processor, Wav2Vec2ForCTC
        _processor = Wav2Vec2Processor.from_pretrained(settings.wav2vec_model)
        _model = Wav2Vec2ForCTC.from_pretrained(settings.wav2vec_model)
        _model.eval()
    return _processor, _model


def _load_waveform(audio_path: str):
    """Load audio as a mono 16 kHz float32 numpy array.

    Prefers soundfile (no extra native deps for WAV — and /analyze always feeds
    a WAV), and falls back to torchaudio if soundfile cannot read the file.
    """
    import numpy as np

    try:
        import soundfile as sf

        data, sample_rate = sf.read(audio_path, dtype="float32", always_2d=True)
        data = data.mean(axis=1)  # mono
        if sample_rate != 16000:
            # Lightweight linear resample — adequate for 16 kHz CTC input.
            new_len = int(round(len(data) * (16000 / sample_rate)))
            if new_len > 1:
                x_old = np.linspace(0.0, 1.0, num=len(data), endpoint=False)
                x_new = np.linspace(0.0, 1.0, num=new_len, endpoint=False)
                data = np.interp(x_new, x_old, data).astype("float32")
        return data
    except Exception as exc:
        print(f"[phoneme_extractor] soundfile load failed ({exc}); trying torchaudio")

    import torchaudio

    waveform, sample_rate = torchaudio.load(audio_path)
    if sample_rate != 16000:
        waveform = torchaudio.transforms.Resample(sample_rate, 16000)(waveform)
    if waveform.shape[0] > 1:
        waveform = waveform.mean(dim=0, keepdim=True)
    return waveform.squeeze().numpy().astype("float32")


def extract_phonemes(audio_path: str) -> list:
    """
    Extract IPA phonemes from audio using Wav2Vec2.
    Returns list of phoneme strings e.g. ['k', 'a', 'l', 'i', 'm', 'e', 'r', 'a']

    Torch is imported lazily so the backend can still start and serve
    curriculum data when the heavy ML stack is not installed. Returns an empty
    list if extraction is unavailable.
    """
    try:
        import torch

        processor, model = _get_model()
        speech = _load_waveform(audio_path)

        # Normalize amplitude so quiet recordings are not under-recognized.
        import numpy as np
        peak = float(np.max(np.abs(speech))) if speech.size else 0.0
        if peak > 0:
            speech = (speech / peak * 0.95).astype("float32")

        inputs = processor(
            speech,
            sampling_rate=16000,
            return_tensors="pt",
            padding=True,
        )

        with torch.no_grad():
            logits = model(**inputs).logits

        predicted_ids = torch.argmax(logits, dim=-1)
        transcription = processor.batch_decode(predicted_ids)

        if transcription and transcription[0]:
            phonemes = transcription[0].strip().split()
            return [p for p in phonemes if p]
        return []

    except Exception as e:
        print(f"[phoneme_extractor] Error: {e}")
        return []
