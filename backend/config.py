import os
from dataclasses import dataclass, field


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _default_lm_provider() -> str:
    explicit = os.getenv("LLM_PROVIDER", "").strip().lower()
    if explicit:
        return explicit
    return "deepseek" if os.getenv("DEEPSEEK_API_KEY") else "lm_studio"


@dataclass
class Settings:
    llm_provider: str = _default_lm_provider()
    llm_timeout_seconds: int = _env_int("LLM_TIMEOUT_SECONDS", 45)
    lm_studio_url: str = os.getenv("LM_STUDIO_URL", "http://localhost:1234")
    lm_studio_model: str = os.getenv("LM_STUDIO_MODEL", "qwen3-14b")
    deepseek_api_key: str = os.getenv("DEEPSEEK_API_KEY", "")
    deepseek_base_url: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    deepseek_model: str = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-pro")
    deepseek_reasoning_effort: str = os.getenv("DEEPSEEK_REASONING_EFFORT", "high")
    deepseek_thinking: str = os.getenv("DEEPSEEK_THINKING", "enabled")
    deepseek_model_fast: str = os.getenv("DEEPSEEK_MODEL_FAST", os.getenv("DEEPSEEK_MODEL", "deepseek-v4-pro"))
    deepseek_model_reasoning: str = os.getenv("DEEPSEEK_MODEL_REASONING", os.getenv("DEEPSEEK_MODEL", "deepseek-v4-pro"))
    deepseek_default_model: str = os.getenv("DEEPSEEK_DEFAULT_MODEL", os.getenv("DEEPSEEK_MODEL", "deepseek-v4-pro"))
    deepseek_default_reasoning_effort: str = os.getenv(
        "DEEPSEEK_DEFAULT_REASONING_EFFORT",
        os.getenv("DEEPSEEK_REASONING_EFFORT", "high"),
    )
    deepseek_max_reasoning_effort: str = os.getenv("DEEPSEEK_MAX_REASONING_EFFORT", "max")
    deepseek_thinking_default: str = os.getenv("DEEPSEEK_THINKING_DEFAULT", os.getenv("DEEPSEEK_THINKING", "enabled"))
    deepseek_fast_thinking: str = os.getenv("DEEPSEEK_FAST_THINKING", "disabled")
    app_env: str = os.getenv("APP_ENV", os.getenv("ENVIRONMENT", "development")).strip().lower()
    debug_llm_routing_enabled: bool = _env_bool(
        "DEBUG_LLM_ROUTING",
        os.getenv("APP_ENV", os.getenv("ENVIRONMENT", "development")).strip().lower()
        in {"dev", "development", "local", "test"},
    )
    # large-v3-turbo is far more accurate for Greek than small and still fast on
    # a multi-core CPU (int8). Override with WHISPER_MODEL if needed.
    whisper_model_size: str = os.getenv("WHISPER_MODEL", "large-v3-turbo")
    whisper_device: str = "cpu"
    whisper_cpu_threads: int = _env_int("WHISPER_CPU_THREADS", 8)
    # Optional external Whisper server (e.g. the DirectML GPU server in
    # tools/whisper-dml). When set + reachable, transcription runs there;
    # otherwise it falls back to local faster-whisper. Empty = disabled.
    whisper_server_url: str = os.getenv("WHISPER_SERVER_URL", "")
    database_path: str = os.path.join(os.path.dirname(__file__), "greek_coach.db")
    data_path: str = os.path.join(os.path.dirname(__file__), "data", "greek_curriculum.json")
    sample_rate: int = 16000
    wav2vec_model: str = "facebook/wav2vec2-lv-60-espeak-cv-ft"
    kokoro_voice: str = "af_heart"
    kokoro_speed: float = 1.0
    # Camb.AI cloud TTS — the primary, high-quality Greek reference voice.
    # Greek (language id 32) is served by the async /tts endpoint, NOT the
    # mars-pro /tts-stream endpoint (mars-pro does not support Greek).
    camb_api_key: str = os.getenv("CAMB_API_KEY", "ad2d3d7b-bcac-4a5a-a157-31859b1f40f1")
    camb_base_url: str = os.getenv("CAMB_BASE_URL", "https://client.camb.ai/apis")
    camb_voice_id: int = _env_int("CAMB_VOICE_ID", 170608)  # Eleni Karagiannis (native Greek, f)
    camb_language: int = _env_int("CAMB_LANGUAGE", 32)       # greek (greece) / el-gr
    camb_timeout_seconds: int = _env_int("CAMB_TIMEOUT_SECONDS", 60)
    camb_poll_seconds: float = float(os.getenv("CAMB_POLL_SECONDS", "0.4"))
    # Chatterbox (resemble-ai) local TTS server — optional. Set CHATTERBOX_URL to a
    # running server (e.g. devnen/Chatterbox-TTS-Server, OpenAI-compatible) to use a
    # free local Greek voice. Empty = disabled (falls through to Camb → Piper).
    chatterbox_url: str = os.getenv("CHATTERBOX_URL", "")
    chatterbox_voice: str = os.getenv("CHATTERBOX_VOICE", "")
    # Engine priority for spoken conversation replies vs careful reference playback.
    # Conversation prioritizes low latency so replies start quickly; reference
    # playback prefers the most natural voice for careful listening. Overridable
    # via env (comma list).
    conversation_tts_order: list = field(
        default_factory=lambda: os.getenv("CONVERSATION_TTS_ORDER", "supertonic,camb,chatterbox,piper").split(",")
    )
    reference_tts_order: list = field(
        default_factory=lambda: os.getenv("REFERENCE_TTS_ORDER", "supertonic,camb,piper").split(",")
    )
    # Obsidian vault for conversation reports + the learner profile.
    obsidian_vault_path: str = os.getenv(
        "OBSIDIAN_VAULT", r"C:\Users\anton\Documents\Obsidian\Second Brain"
    )
    obsidian_subfolder: str = os.getenv("OBSIDIAN_SUBFOLDER", "GreekΦωνή")
    piper_model_path: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "el_GR-rapunzelina-low.onnx")
    )
    piper_config_path: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "el_GR-rapunzelina-low.onnx.json")
    )
    piper_model_medium_path: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "el_GR-rapunzelina-medium.onnx")
    )
    piper_config_medium_path: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "el_GR-rapunzelina-medium.onnx.json")
    )
    piper_executable: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "tools", "piper", "piper.exe")
    )
    piper_espeak_data_path: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "tools", "piper", "espeak-ng-data")
    )
    piper_espeak_dll: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "tools", "piper", "espeak-ng.dll")
    )
    # Supertonic — local, offline ONNX Greek voice (supertone-inc/supertonic).
    # Runs as a persistent worker in its own venv (tools/supertonic/py/.venv) so
    # the ~380MB model load happens once, not per word. Greek is native (unicode
    # model, no espeak). Preferred first for reference so playback is offline and
    # never depends on the cloud or a babble-prone fallback. F1 = chosen voice.
    supertonic_python: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "tools", "supertonic", "py", ".venv", "Scripts", "python.exe")
    )
    supertonic_worker: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "tools", "supertonic", "py", "serve_stdin.py")
    )
    supertonic_onnx_dir: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "tools", "supertonic", "assets", "onnx")
    )
    supertonic_style_dir: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "tools", "supertonic", "assets", "voice_styles")
    )
    supertonic_voice: str = os.getenv("SUPERTONIC_VOICE", "F1")
    supertonic_steps: int = _env_int("SUPERTONIC_STEPS", 10)
    supertonic_speed: float = float(os.getenv("SUPERTONIC_SPEED", "1.0"))
    supertonic_speed_slow: float = float(os.getenv("SUPERTONIC_SPEED_SLOW", "0.8"))
    supertonic_startup_timeout: int = _env_int("SUPERTONIC_STARTUP_TIMEOUT", 90)
    espeak_language: str = "el"  # Modern Greek
    max_recording_seconds: int = 15
    cors_origins: list = field(default_factory=lambda: ["http://localhost:5173", "http://localhost:3000"])


settings = Settings()
