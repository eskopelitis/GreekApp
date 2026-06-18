# PronounceAI — Local Pronunciation Coach
### Design Document v1.0
**Stack: 100% Free & Local | AMD RX 7900 XT (20GB) | LM Studio**

---

## 1. What This System Does

You speak into your mic in a target language. The system:
1. Captures your audio
2. Transcribes what you said **and** extracts the phonemes you actually produced
3. Compares your phonemes to how the word is *supposed* to sound
4. Sends that gap analysis to a local LLM (via LM Studio)
5. The LLM writes a human correction in plain English
6. A local TTS model **speaks the correction back to you out loud**

No cloud. No API tokens. Everything runs on your machine.

---

## 2. The Full Pipeline (Visual)

```
[Your Mic]
    │
    ▼
[faster-whisper]          ← Free, runs on ROCm/CPU
    │
    ├──► Transcript text  (what words you said)
    │
    └──► Word timestamps  (timing of each word)
         │
         ▼
[Wav2Vec2 Phoneme Extractor]   ← Free, HuggingFace model
    │
    └──► Your phoneme sequence  e.g. /h ɛ ˈl oʊ/
         │
         ▼
[eSpeak-NG Reference Generator]  ← Free, runs offline
    │
    └──► Target phoneme sequence  e.g. /h ə ˈl oʊ/
         │
         ▼
[GOP Scorer]              ← Algorithm, no model needed
    │
    └──► Per-phoneme scores + diff list
         │
         ▼
[LM Studio API]           ← Qwen3 14B Q4_K_M on your 7900 XT
    │
    └──► Natural language feedback: "Your 'ε' sounds too open,
         try pulling your tongue slightly higher..."
         │
         ▼
[Kokoro-82M TTS]          ← Free, Apache 2.0, runs fast on CPU
    │
    ▼
[Speaker / Headphones]    ← Feedback spoken back to you
```

---

## 3. Component Breakdown

### 3.1 Speech-to-Text — `faster-whisper`

**Why:** OpenAI Whisper is the gold standard for free STT. `faster-whisper` is a reimplementation that is 4x faster and uses less memory.

**What it gives you:**
- Full transcript
- Word-level timestamps
- Language detection (auto-detects what language you're speaking)
- Confidence scores per word

**Install:**
```bash
pip install faster-whisper
```

**Usage snippet:**
```python
from faster_whisper import WhisperModel

model = WhisperModel("base", device="cpu")  # or "cuda" if ROCm is set up
segments, info = model.transcribe("recording.wav", word_timestamps=True)

for segment in segments:
    for word in segment.words:
        print(f"{word.word} | start: {word.start} | end: {word.end}")
```

**Model sizes for your GPU:**
| Model | VRAM | Speed | Accuracy |
|-------|------|-------|----------|
| `tiny` | ~1GB | Very fast | OK for practice |
| `base` | ~1GB | Fast | Good |
| `small` | ~2GB | Moderate | Better |
| `medium` | ~5GB | Moderate | Great |
| `large-v3` | ~10GB | Slower | Best |

> **Recommendation:** Use `medium` or `large-v3`. Your 7900 XT has 20GB so either fits easily alongside the LLM if you run them sequentially (not simultaneously).

**AMD ROCm note:** Set `device="cuda"` — ROCm maps to the same interface. If it falls back to CPU, it still works, just slower.

---

### 3.2 Phoneme Extraction from YOUR Audio — `Wav2Vec2`

**Why:** Wav2Vec2 (Meta, free via HuggingFace) is a model trained on raw audio waveforms. It can extract the actual phoneme sequence *you* produced — not just guess from the text.

**How it works:** It listens to the audio and outputs a sequence of phoneme tokens (like `/h ɛ l oʊ/`) based on what it actually heard in the waveform.

**Install:**
```bash
pip install transformers torchaudio
```

**Usage snippet:**
```python
from transformers import Wav2Vec2Processor, Wav2Vec2ForCTC
import torch
import torchaudio

# Load multilingual phoneme model
processor = Wav2Vec2Processor.from_pretrained("facebook/wav2vec2-lv-60-espeak-cv-ft")
model = Wav2Vec2ForCTC.from_pretrained("facebook/wav2vec2-lv-60-espeak-cv-ft")

# Load audio
waveform, sample_rate = torchaudio.load("recording.wav")
if sample_rate != 16000:
    waveform = torchaudio.functional.resample(waveform, sample_rate, 16000)

# Extract phonemes
inputs = processor(waveform.squeeze(), sampling_rate=16000, return_tensors="pt")
with torch.no_grad():
    logits = model(**inputs).logits

predicted_ids = torch.argmax(logits, dim=-1)
phonemes = processor.batch_decode(predicted_ids)
print(phonemes)  # e.g. ['h ɛ l oʊ']
```

**Best free models on HuggingFace:**
- `facebook/wav2vec2-lv-60-espeak-cv-ft` — multilingual, outputs IPA phonemes
- `facebook/wav2vec2-base-960h` — English only, faster
- `jonatasgrosman/wav2vec2-large-xlsr-53-english` — great English accuracy

---

### 3.3 Reference Phonemes — `eSpeak-NG`

**Why:** You need to know what the word is *supposed* to sound like in IPA. eSpeak-NG is a free offline speech synthesizer that can also output IPA phoneme strings for any word in 100+ languages.

**Install:**
```bash
# Linux
sudo apt install espeak-ng

# Windows: download installer from https://github.com/espeak-ng/espeak-ng/releases
```

**Usage snippet (Python via subprocess):**
```python
import subprocess

def get_reference_phonemes(word: str, language: str = "en") -> str:
    """
    Returns IPA phoneme string for a word.
    language codes: en, es, fr, de, ja, zh, ar, etc.
    """
    result = subprocess.run(
        ["espeak-ng", "-v", language, "--ipa", "-q", word],
        capture_output=True, text=True
    )
    return result.stdout.strip()

# Example
print(get_reference_phonemes("hello", "en"))    # → h ə l oʊ
print(get_reference_phonemes("hola", "es"))     # → o l a
print(get_reference_phonemes("bonjour", "fr"))  # → b ɔ̃ ʒ u ʁ
```

---

### 3.4 Pronunciation Scoring — GOP Algorithm

**What is GOP?** "Goodness of Pronunciation" is a well-established algorithm in speech research. It compares your phonemes to reference phonemes and produces a score per phoneme. No ML model needed — it's a comparison function.

**Simple implementation:**
```python
def score_pronunciation(user_phonemes: list, reference_phonemes: list) -> dict:
    """
    Compare user's phoneme sequence to reference.
    Returns per-phoneme match scores and a list of errors.
    """
    errors = []
    matches = 0

    # Align sequences (simple version — use edit distance for production)
    for i, (user_p, ref_p) in enumerate(zip(user_phonemes, reference_phonemes)):
        if user_p == ref_p:
            matches += 1
        else:
            errors.append({
                "position": i,
                "expected": ref_p,
                "produced": user_p,
            })

    score = matches / max(len(reference_phonemes), 1)

    return {
        "overall_score": round(score * 100, 1),
        "errors": errors,
        "user_phonemes": user_phonemes,
        "reference_phonemes": reference_phonemes
    }
```

For production quality, replace the simple zip with **Levenshtein alignment** (edit distance) so insertions/deletions are handled properly:
```bash
pip install editdistance python-Levenshtein
```

---

### 3.5 Local LLM — LM Studio + Qwen3 14B

**Why Qwen3 14B for your card:**
- Your RX 7900 XT has **20GB VRAM** — Qwen3 14B at Q4_K_M needs ~9GB, leaving room to breathe
- Qwen3 supports **100+ languages natively** — critical for a multilingual tutor
- Runs at ~60 tokens/sec on your card — fast enough for real-time conversation
- Free, open weights, available in LM Studio's model browser

**LM Studio setup:**
1. Download LM Studio from `lmstudio.ai`
2. Search for `Qwen3-14B-Q4_K_M` in the model browser
3. Load it and enable **Local Server** (default port: `1234`)
4. LM Studio exposes an OpenAI-compatible API — no SDK needed

**API call from Python:**
```python
import requests
import json

def get_llm_feedback(scoring_result: dict, word: str, language: str) -> str:
    """Send phoneme scoring to LM Studio and get coaching feedback."""

    prompt = f"""
You are a language pronunciation coach. A student is learning {language}.

They tried to say the word: "{word}"

Phoneme analysis:
- What they said (IPA): {' '.join(scoring_result['user_phonemes'])}
- What it should be (IPA): {' '.join(scoring_result['reference_phonemes'])}
- Score: {scoring_result['overall_score']}%
- Specific errors: {json.dumps(scoring_result['errors'], indent=2)}

Give a SHORT, friendly correction (2-3 sentences max). Explain:
1. What specifically they got wrong
2. How to physically position their mouth/tongue to fix it
3. A simple tip or comparison to help them remember

Do NOT use IPA symbols in your response — speak in plain English.
"""

    response = requests.post(
        "http://localhost:1234/v1/chat/completions",
        headers={"Content-Type": "application/json"},
        json={
            "model": "qwen3-14b",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 200
        }
    )

    return response.json()["choices"][0]["message"]["content"]
```

**Alternative models for your 7900 XT (20GB):**
| Model | Size | Multilingual | Speed |
|-------|------|-------------|-------|
| Qwen3 14B Q4_K_M | ~9GB | ✅ 100+ langs | ~60 tok/s |
| Mistral Small 3.1 | ~14GB | ✅ Good | ~45 tok/s |
| Phi-4 14B Q4_K_M | ~9GB | ✅ Good | ~60 tok/s |
| Llama 3.1 8B Q5_K_M | ~6GB | Partial | ~90 tok/s |

> **Top pick: Qwen3 14B** — it has the best multilingual phoneme and linguistic knowledge for language tutoring.

---

### 3.6 Text-to-Speech — Kokoro-82M

**Why:** Kokoro is a free, Apache 2.0 licensed TTS model with only 82M parameters. It runs fast on CPU so it doesn't compete with your GPU running the LLM. Quality is near ElevenLabs level.

**Install:**
```bash
pip install kokoro sounddevice numpy
# Also needs: pip install misaki[en]  (for English phonemizer)
```

**Usage snippet:**
```python
from kokoro import KPipeline
import sounddevice as sd
import numpy as np

pipeline = KPipeline(lang_code='a')  # 'a' = American English

def speak(text: str):
    """Convert text to speech and play it."""
    generator = pipeline(text, voice='af_heart', speed=1.0)
    for _, _, audio in generator:
        sd.play(np.array(audio), samplerate=24000)
        sd.wait()

# Example
speak("Your pronunciation was close! Try rounding your lips more for that 'o' sound.")
```

**Voice options in Kokoro:**
- `af_heart` — American female, warm and clear (best for tutoring)
- `am_michael` — American male
- `bf_emma` — British female
- Various other accents available

---

## 4. Full Project File Structure

```
pronounce-ai/
├── main.py                  ← Entry point, orchestrates the pipeline
├── config.py                ← Language settings, model paths, LM Studio URL
├── pipeline/
│   ├── recorder.py          ← Mic capture (sounddevice)
│   ├── transcriber.py       ← faster-whisper STT
│   ├── phoneme_extractor.py ← Wav2Vec2 user phonemes
│   ├── reference.py         ← eSpeak-NG reference phonemes
│   ├── scorer.py            ← GOP comparison algorithm
│   ├── llm_client.py        ← LM Studio API calls
│   └── speaker.py           ← Kokoro TTS output
├── ui/
│   └── cli.py               ← Simple terminal UI (or swap for a GUI later)
├── models/                  ← Downloaded HuggingFace models cached here
├── requirements.txt
└── README.md
```

---

## 5. `main.py` — Putting It All Together

```python
from pipeline.recorder import record_audio
from pipeline.transcriber import transcribe
from pipeline.phoneme_extractor import extract_user_phonemes
from pipeline.reference import get_reference_phonemes
from pipeline.scorer import score_pronunciation
from pipeline.llm_client import get_llm_feedback
from pipeline.speaker import speak
import config

def run_session(target_word: str, language: str = "en"):
    print(f"\n🎤 Say the word: '{target_word}' ({language})")
    print("Press ENTER to start recording, ENTER again to stop...")
    input()

    # Step 1: Record
    audio_path = record_audio()
    print("✅ Recording captured")

    # Step 2: Transcribe
    transcript, word_data = transcribe(audio_path)
    print(f"📝 You said: '{transcript}'")

    # Step 3: Extract phonemes from user's audio
    user_phonemes = extract_user_phonemes(audio_path)
    print(f"🔊 Your phonemes: {user_phonemes}")

    # Step 4: Get reference phonemes
    ref_phonemes = get_reference_phonemes(target_word, language)
    print(f"🎯 Target phonemes: {ref_phonemes}")

    # Step 5: Score
    result = score_pronunciation(user_phonemes, ref_phonemes)
    print(f"📊 Score: {result['overall_score']}%")

    # Step 6: Get LLM feedback
    feedback = get_llm_feedback(result, target_word, language)
    print(f"\n💬 Coach: {feedback}")

    # Step 7: Speak it back
    speak(feedback)


if __name__ == "__main__":
    # Example session
    run_session("bonjour", language="French")
```

---

## 6. `requirements.txt`

```
faster-whisper
transformers
torchaudio
torch
sounddevice
numpy
requests
editdistance
kokoro
misaki[en]
```

---

## 7. Installation Order (Do This First)

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install PyTorch with ROCm support (for your AMD GPU)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm6.0

# 3. Install project dependencies
pip install -r requirements.txt

# 4. Install eSpeak-NG (system level)
sudo apt install espeak-ng       # Linux
# or download installer for Windows from GitHub releases

# 5. Download Wav2Vec2 model (happens automatically on first run,
#    but you can pre-download it):
python -c "from transformers import Wav2Vec2Processor; Wav2Vec2Processor.from_pretrained('facebook/wav2vec2-lv-60-espeak-cv-ft')"

# 6. Start LM Studio, load Qwen3-14B-Q4_K_M, enable local server on port 1234
```

---

## 8. LM Studio Configuration

| Setting | Value |
|---------|-------|
| Port | 1234 (default) |
| Model | Qwen3 14B Q4_K_M |
| Context length | 4096 (enough for feedback) |
| GPU layers | ALL (your 7900 XT can handle it) |
| Temperature | 0.7 |

**ROCm tip:** In LM Studio settings, make sure GPU acceleration is enabled. LM Studio has ROCm support built in for officially supported AMD cards — the RX 7900 XT is on that list.

---

## 9. Limitations & Known Gaps

| Issue | Notes |
|-------|-------|
| Wav2Vec2 phoneme alignment isn't perfect | Works best for single words; full sentences may drift |
| ROCm on Windows is less stable than Linux | If on Windows, consider WSL2 for the Python pipeline |
| Kokoro is mainly English-optimized | For non-English TTS feedback, consider switching to Piper TTS (multilingual) |
| First run downloads ~1.5GB of models | Cache them in `/models/` to avoid re-downloading |
| LM Studio and Wav2Vec2 can't both use GPU simultaneously on 20GB | Run them sequentially (which `main.py` already does) |

---

## 10. Phase 2 Enhancements (After Basic Version Works)

- **Sentence-level practice** — extend from single words to full sentences
- **Flashcard mode** — LLM generates 10 new words from a topic, you practice each
- **Progress tracking** — store scores in SQLite, plot improvement over time
- **GUI** — wrap in a simple Gradio or Tkinter interface
- **Native speaker reference audio** — instead of eSpeak, use real audio samples from Forvo API (free tier) as the reference phoneme source
- **Piper TTS** — swap Kokoro for Piper if you need the feedback spoken in the target language (e.g., a French voice correcting your French)

---

*Built to run 100% locally. Zero cloud. Zero API costs.*
