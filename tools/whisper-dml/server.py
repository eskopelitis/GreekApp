import os
import tempfile
import time
from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile


MODEL_ID = os.getenv("WHISPER_DML_MODEL", "onnx-community/whisper-large-v3-turbo")
FALLBACK_EXPORT_MODEL = os.getenv("WHISPER_DML_EXPORT_MODEL", "openai/whisper-large-v3-turbo")
PROVIDER = os.getenv("WHISPER_DML_PROVIDER", "DmlExecutionProvider")

app = FastAPI(title="GreekPhone Whisper DirectML", version="1.0.0")

_pipe = None
_loaded_at = None
_load_error = ""


def _load_pipeline():
    """Load a warm ONNX Runtime Whisper pipeline on DirectML.

    Default model is a pre-exported ONNX Community large-v3-turbo build. If that
    repo layout changes, set WHISPER_DML_MODEL to another ONNX Whisper repo or
    WHISPER_DML_EXPORT_MODEL to export from a Transformers model locally.
    """
    global _pipe, _loaded_at, _load_error
    if _pipe is not None:
        return _pipe

    started = time.perf_counter()
    try:
        from optimum.onnxruntime import ORTModelForSpeechSeq2Seq
        from transformers import AutoProcessor, pipeline

        try:
            model = ORTModelForSpeechSeq2Seq.from_pretrained(
                MODEL_ID,
                provider=PROVIDER,
                use_cache=True,
            )
            processor = AutoProcessor.from_pretrained(MODEL_ID)
            source = MODEL_ID
        except Exception:
            # Slower first run, but keeps the script usable if the pre-exported
            # community repo is unavailable.
            model = ORTModelForSpeechSeq2Seq.from_pretrained(
                FALLBACK_EXPORT_MODEL,
                export=True,
                provider=PROVIDER,
                use_cache=True,
            )
            processor = AutoProcessor.from_pretrained(FALLBACK_EXPORT_MODEL)
            source = FALLBACK_EXPORT_MODEL

        _pipe = pipeline(
            "automatic-speech-recognition",
            model=model,
            tokenizer=processor.tokenizer,
            feature_extractor=processor.feature_extractor,
        )
        _pipe.model_source = source
        _loaded_at = round(time.perf_counter() - started, 2)
        _load_error = ""
        return _pipe
    except Exception as exc:
        _load_error = str(exc)
        raise


@app.on_event("startup")
async def startup():
    if os.getenv("WHISPER_DML_WARM", "1") != "0":
        try:
            _load_pipeline()
        except Exception as exc:
            print(f"[whisper-dml] warmup failed: {exc}")


@app.get("/health")
async def health():
    return {
        "status": "ok" if _pipe is not None or not _load_error else "error",
        "model": MODEL_ID,
        "provider": PROVIDER,
        "loaded": _pipe is not None,
        "load_seconds": _loaded_at,
        "error": _load_error,
    }


@app.post("/inference")
async def inference(
    audio: UploadFile = File(...),
    language: str = Form(default="el"),
    initial_prompt: str = Form(default=""),
):
    pipe = _load_pipeline()
    suffix = Path(audio.filename or "audio.wav").suffix or ".wav"
    started = time.perf_counter()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tf:
        tf.write(await audio.read())
        path = tf.name

    try:
        generate_kwargs = {"task": "transcribe"}
        if language and language != "auto":
            generate_kwargs["language"] = language
        # Transformers' ASR pipeline support for initial prompts varies by
        # version/model; keep the API accepting it but avoid passing unsupported
        # kwargs that would break the server.
        result = pipe(path, generate_kwargs=generate_kwargs)
        return {
            "transcript": (result.get("text") or "").strip(),
            "words": [],
            "language": language,
            "language_probability": 0.0,
            "engine": "directml-onnx",
            "seconds": round(time.perf_counter() - started, 3),
            "model": getattr(pipe, "model_source", MODEL_ID),
            "provider": PROVIDER,
        }
    finally:
        try:
            os.unlink(path)
        except Exception:
            pass
