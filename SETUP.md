# GreekΦωνή — Setup Guide

## Quick Start (Windows)

```powershell
cd C:\Users\anton\GreekApp
.\start.ps1
```

Opens at http://localhost:5173

---

## Prerequisites

### 1. Python 3.10+
```powershell
python --version
```

### 2. Node.js 18+
```powershell
node --version
```

### 3. AI provider for coaching/generation

#### Option A: DeepSeek API
1. Copy `.env.example` to `.env` in `C:\Users\anton\GreekApp`
2. Paste your key on this line:

```powershell
DEEPSEEK_API_KEY=paste-your-deepseek-key-here
```

3. Keep or adjust these defaults:

```powershell
LLM_PROVIDER=deepseek
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-pro
DEEPSEEK_REASONING_EFFORT=high
DEEPSEEK_THINKING=enabled
```

The start script loads `.env` automatically before the backend starts. The key is
only read by the Python backend; it is not exposed to the React frontend.

#### Option B: LM Studio local fallback
1. Download from lmstudio.ai
2. Search for `Qwen3-14B-Q4_K_M`
3. Load model → Server tab → Start Server (port 1234)

### 4. eSpeak-NG (for reference phonemes)
Download installer: https://github.com/espeak-ng/espeak-ng/releases
Add to PATH during install.

### 5. ffmpeg (for audio conversion)
Download: https://ffmpeg.org/download.html
Add `ffmpeg/bin` to PATH.

### 6. Piper TTS (for free local Greek voice)

**Piper binaries** — download the Windows release from https://github.com/rhasspy/piper/releases  
Extract into `tools/piper/` so you get `tools/piper/piper.exe` and the accompanying DLLs.

**Greek voice model** — download from HuggingFace:  
https://huggingface.co/rhasspy/piper-voices/tree/main/el/el_GR/rapunzelina

Download both `low` and `medium` variants (`.onnx` + `.onnx.json` for each) and place them at the **repo root**:

```text
GreekApp/el_GR-rapunzelina-low.onnx
GreekApp/el_GR-rapunzelina-low.onnx.json
GreekApp/el_GR-rapunzelina-medium.onnx
GreekApp/el_GR-rapunzelina-medium.onnx.json
```

Greek target text will prefer Piper. English coaching feedback can still use Kokoro.

### 7. Supertonic TTS models (optional — high-quality TTS)

Download the four ONNX models from HuggingFace:  
https://huggingface.co/Supertone/supertonic-3

Place them in `tools/supertonic/assets/onnx/`:

```text
tools/supertonic/assets/onnx/text_encoder.onnx        (~35 MB)
tools/supertonic/assets/onnx/duration_predictor.onnx
tools/supertonic/assets/onnx/vector_estimator.onnx    (~245 MB)
tools/supertonic/assets/onnx/vocoder.onnx             (~97 MB)
```

Then install the Python package:
```powershell
cd tools/supertonic/py
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install supertonic
```

### 7. PyTorch with ROCm (AMD GPU)
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm6.0
pip install -r requirements.txt
```

---

## Manual Start

### Backend
```powershell
cd backend
.\venv\Scripts\Activate.ps1
python main.py
# → FastAPI at http://127.0.0.1:8000
# → Docs at http://127.0.0.1:8000/docs
```

### Frontend
```powershell
cd frontend
npm install
npm run dev
# → React at http://localhost:5173
```

---

## Architecture

```
Browser (React + Vite)
    ↕ REST API
FastAPI (Python)
    ├── faster-whisper      ← Speech-to-text
    ├── Wav2Vec2            ← Phoneme extraction
    ├── eSpeak-NG           ← Reference phonemes
    ├── GOP Scorer          ← Pronunciation scoring
    ├── AI provider         ← DeepSeek API or LM Studio coaching
    ├── Kokoro TTS          ← Spoken feedback
    └── SQLite              ← Progress tracking
```

## Features vs Duolingo

| Feature | Duolingo | GreekΦωνή |
|---------|----------|-----------|
| Pronunciation feedback | ★☆☆ Generic | ★★★ Per-phoneme IPA analysis |
| Grammar depth | ★☆☆ Surface | ★★★ Full declension tables |
| IPA display | ✗ | ✓ Everywhere |
| Spaced repetition | Gamified streaks | SM-2 algorithm |
| Progress tracking | Hearts/gems | Real phoneme error analysis |
| AI coaching | ✗ | ✓ LLM explains mouth position |
| Offline | ✗ | ✓ 100% local |
| Cost | $13/mo | Free |
