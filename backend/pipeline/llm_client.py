import logging
import threading
import time
from dataclasses import dataclass
from enum import Enum

import requests
from config import settings


logger = logging.getLogger(__name__)


class LLMConfigurationError(RuntimeError):
    pass


class LLMTask(str, Enum):
    LESSON_GENERATION = "lesson_generation"
    REPAIR_GENERATION = "repair_generation"
    CHECKPOINT_GENERATION = "checkpoint_generation"
    CHECKPOINT_GRADING = "checkpoint_grading"
    PROGRESS_EVALUATION = "progress_evaluation"
    PLACEMENT_EVALUATION = "placement_evaluation"
    STUDY_NEXT = "study_next"
    MISTAKE_THEME_ANALYSIS = "mistake_theme_analysis"
    CONVERSATION_REPLY = "conversation_reply"
    CONVERSATION_TURN_SCORING = "conversation_turn_scoring"
    CONVERSATION_FINAL_REPORT = "conversation_final_report"
    QUICK_LESSON_HELP = "quick_lesson_help"
    GRAMMAR_EXPLANATION = "grammar_explanation"
    VOCABULARY_EXPLANATION = "vocabulary_explanation"
    SENTENCE_BUILDER_FEEDBACK = "sentence_builder_feedback"
    EXERCISE_GENERATION = "exercise_generation"
    SONG_ANALYSIS = "song_analysis"
    SONG_LESSON_GENERATION = "song_lesson_generation"
    REWARD_MESSAGE = "reward_message"
    UI_MICROCOPY = "ui_microcopy"


MAX_REASONING_TASKS = {
    LLMTask.LESSON_GENERATION,
    LLMTask.REPAIR_GENERATION,
    LLMTask.CHECKPOINT_GENERATION,
    LLMTask.CHECKPOINT_GRADING,
    LLMTask.PROGRESS_EVALUATION,
    LLMTask.PLACEMENT_EVALUATION,
    LLMTask.STUDY_NEXT,
    LLMTask.MISTAKE_THEME_ANALYSIS,
    LLMTask.CONVERSATION_FINAL_REPORT,
    LLMTask.SONG_ANALYSIS,
    LLMTask.SONG_LESSON_GENERATION,
}

HIGH_REASONING_TASKS = {
    LLMTask.CONVERSATION_TURN_SCORING,
    LLMTask.GRAMMAR_EXPLANATION,
    LLMTask.VOCABULARY_EXPLANATION,
    LLMTask.SENTENCE_BUILDER_FEEDBACK,
    LLMTask.EXERCISE_GENERATION,
    LLMTask.QUICK_LESSON_HELP,
}

FAST_TASKS = {
    LLMTask.CONVERSATION_REPLY,
    LLMTask.REWARD_MESSAGE,
    LLMTask.UI_MICROCOPY,
}


@dataclass(frozen=True)
class LLMRoute:
    provider: str
    task_type: str
    model: str
    thinking: str | None = None
    reasoning_effort: str | None = None
    timeout_class: str = "standard"
    cache_recommended: bool = False
    unknown_task: bool = False

    def to_public_dict(self) -> dict:
        return {
            "provider": self.provider,
            "task_type": self.task_type,
            "model": self.model,
            "thinking": self.thinking,
            "reasoning_effort": self.reasoning_effort,
            "timeout_class": self.timeout_class,
            "cache_recommended": self.cache_recommended,
            "unknown_task": self.unknown_task,
        }


def _active_provider() -> str:
    provider = (settings.llm_provider or "lm_studio").strip().lower()
    if provider in {"deepseek", "lm_studio"}:
        return provider
    return "lm_studio"


def llm_source() -> str:
    return "deepseek" if _active_provider() == "deepseek" else "local_lm"


def _chat_url(provider: str) -> str:
    if provider == "deepseek":
        return settings.deepseek_base_url.rstrip("/") + "/chat/completions"
    return settings.lm_studio_url.rstrip("/") + "/v1/chat/completions"


def _model_for(provider: str) -> str:
    if provider == "deepseek":
        return settings.deepseek_model
    return settings.lm_studio_model


def _setting(name: str, fallback: str = "") -> str:
    value = getattr(settings, name, "")
    value = str(value or "").strip()
    return value or fallback


def _legacy_deepseek_model() -> str:
    return _setting("deepseek_model", "deepseek-v4-pro")


def _deepseek_default_model() -> str:
    return _setting("deepseek_default_model") or _legacy_deepseek_model()


def _deepseek_fast_model() -> str:
    return _setting("deepseek_model_fast") or _legacy_deepseek_model()


def _deepseek_reasoning_model() -> str:
    return _setting("deepseek_model_reasoning") or _legacy_deepseek_model()


def _deepseek_default_effort() -> str:
    return _setting("deepseek_default_reasoning_effort") or _setting("deepseek_reasoning_effort", "high")


def _deepseek_max_effort() -> str:
    return _setting("deepseek_max_reasoning_effort", "max")


def _deepseek_default_thinking() -> str:
    return _setting("deepseek_thinking_default") or _setting("deepseek_thinking", "enabled")


def _deepseek_fast_thinking() -> str:
    return _setting("deepseek_fast_thinking", "disabled")


def _coerce_task(task_type: LLMTask | str | None) -> tuple[LLMTask | None, bool, str]:
    if task_type is None:
        return None, False, "default"
    if isinstance(task_type, LLMTask):
        return task_type, False, task_type.value
    raw = str(task_type).strip()
    if not raw:
        return None, False, "default"
    for task in LLMTask:
        if raw == task.value or raw.upper() == task.name:
            return task, False, task.value
    return None, True, raw


def _thinking_enabled(thinking: str | None) -> bool:
    return (thinking or "").strip().lower() in {"enabled", "on", "true", "1", "yes"}


def resolve_llm_route(task_type: LLMTask | str | None = None, provider: str | None = None) -> LLMRoute:
    provider = provider or _active_provider()
    task, unknown, task_label = _coerce_task(task_type)
    if unknown:
        logger.warning("Unknown LLM task_type %r; using default routing", task_type)

    if provider != "deepseek":
        return LLMRoute(
            provider=provider,
            task_type=task_label,
            model=_model_for(provider),
            timeout_class="standard",
            unknown_task=unknown,
        )

    if task in MAX_REASONING_TASKS:
        model = _deepseek_reasoning_model()
        thinking = _deepseek_default_thinking()
        effort = _deepseek_max_effort()
        timeout_class = "long"
        cache_recommended = True
    elif task in HIGH_REASONING_TASKS:
        model = _deepseek_reasoning_model()
        thinking = _deepseek_default_thinking()
        effort = _deepseek_default_effort()
        timeout_class = "standard"
        cache_recommended = False
    elif task in FAST_TASKS:
        model = _deepseek_fast_model()
        thinking = _deepseek_fast_thinking()
        effort = None
        timeout_class = "fast"
        cache_recommended = False
    else:
        model = _deepseek_default_model()
        thinking = _deepseek_default_thinking()
        effort = _deepseek_default_effort()
        timeout_class = "standard"
        cache_recommended = False

    if not _thinking_enabled(thinking):
        effort = None

    return LLMRoute(
        provider=provider,
        task_type=task_label,
        model=model,
        thinking=thinking,
        reasoning_effort=effort,
        timeout_class=timeout_class,
        cache_recommended=cache_recommended,
        unknown_task=unknown,
    )


def _headers_for(provider: str) -> dict:
    headers = {"Content-Type": "application/json"}
    if provider == "deepseek":
        if not settings.deepseek_api_key:
            raise LLMConfigurationError("DEEPSEEK_API_KEY is not configured")
        headers["Authorization"] = f"Bearer {settings.deepseek_api_key}"
    return headers


def get_llm_status() -> dict:
    """Return non-sensitive status for the currently configured LLM provider."""
    provider = _active_provider()
    if provider == "deepseek":
        return {
            "provider": "deepseek",
            "label": "DeepSeek",
            "model": settings.deepseek_model,
            "default_model": _deepseek_default_model(),
            "fast_model": _deepseek_fast_model(),
            "reasoning_model": _deepseek_reasoning_model(),
            "default_reasoning_effort": _deepseek_default_effort(),
            "max_reasoning_effort": _deepseek_max_effort(),
            "thinking_default": _deepseek_default_thinking(),
            "fast_thinking": _deepseek_fast_thinking(),
            "base_url": settings.deepseek_base_url,
            "api_key_configured": bool(settings.deepseek_api_key),
            "available": bool(settings.deepseek_api_key),
        }

    available = _lm_studio_available_cached()
    return {
        "provider": "lm_studio",
        "label": "LM Studio",
        "model": settings.lm_studio_model,
        "base_url": settings.lm_studio_url,
        "api_key_configured": False,
        "available": available,
    }


# A live availability probe to a down LM Studio costs ~4s on Windows (localhost
# resolves to both ::1 and 127.0.0.1, so the 2s connect timeout is paid twice).
# Calling it on every request made Home block for seconds. Strategy:
# stale-while-revalidate — return the last-known value instantly and refresh in a
# background thread. No request ever blocks on the probe; the worst case is the
# status being up to ~TTL seconds stale, which is harmless for a status flag.
_LM_STATUS_TTL_SECONDS = 30.0
_lm_status_cache: dict = {"ts": 0.0, "available": False, "probed": False, "probing": False}
_lm_status_lock = threading.Lock()


def _probe_lm_studio() -> bool:
    try:
        r = requests.get(settings.lm_studio_url.rstrip("/") + "/v1/models", timeout=2)
        return r.status_code == 200
    except Exception:
        return False


def _refresh_lm_status() -> None:
    available = _probe_lm_studio()
    import time

    with _lm_status_lock:
        _lm_status_cache["available"] = available
        _lm_status_cache["ts"] = time.monotonic()
        _lm_status_cache["probed"] = True
        _lm_status_cache["probing"] = False


def _lm_studio_available_cached() -> bool:
    import time

    now = time.monotonic()
    with _lm_status_lock:
        fresh = _lm_status_cache["probed"] and (now - _lm_status_cache["ts"] < _LM_STATUS_TTL_SECONDS)
        if fresh:
            return _lm_status_cache["available"]
        # First-ever probe: do it inline once so the very first read is accurate.
        if not _lm_status_cache["probed"]:
            _lm_status_cache["probing"] = True
            inline = True
        elif not _lm_status_cache["probing"]:
            # Stale but already probed: refresh in the background, serve stale now.
            _lm_status_cache["probing"] = True
            inline = False
        else:
            return _lm_status_cache["available"]
    if inline:
        _refresh_lm_status()
        with _lm_status_lock:
            return _lm_status_cache["available"]
    threading.Thread(target=_refresh_lm_status, daemon=True).start()
    return _lm_status_cache["available"]


def _build_chat_payload(
    prompt: str,
    max_tokens: int,
    temperature: float,
    task_type: LLMTask | str | None = None,
) -> tuple[dict, LLMRoute]:
    provider = _active_provider()
    route = resolve_llm_route(task_type, provider=provider)
    payload = {
        "model": route.model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "stream": False,
    }

    if provider == "deepseek":
        if route.thinking:
            # This project posts raw OpenAI-compatible JSON, so DeepSeek's
            # `extra_body={"thinking": ...}` option is represented directly.
            payload["thinking"] = {"type": route.thinking}
        if route.reasoning_effort:
            payload["reasoning_effort"] = route.reasoning_effort
        if not _thinking_enabled(route.thinking):
            payload["temperature"] = temperature
    else:
        payload["temperature"] = temperature

    return payload, route


def _response_content(data: dict) -> str:
    choices = data.get("choices") or []
    if not choices:
        return ""
    message = choices[0].get("message") or {}
    content = message.get("content") or ""
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict):
                parts.append(str(item.get("text") or item.get("content") or ""))
            else:
                parts.append(str(item))
        return "".join(parts).strip()
    return str(content).strip()


def call_llm_text(
    prompt: str,
    max_tokens: int,
    temperature: float,
    task_type: LLMTask | str | None = None,
) -> str:
    """Call the configured OpenAI-compatible chat backend and return final text."""
    provider = _active_provider()
    payload, route = _build_chat_payload(prompt, max_tokens, temperature, task_type)
    started = time.perf_counter()

    try:
        response = requests.post(
            _chat_url(provider),
            headers=_headers_for(provider),
            json=payload,
            timeout=settings.llm_timeout_seconds,
        )
        response.raise_for_status()
        elapsed_ms = int((time.perf_counter() - started) * 1000)
        logger.info(
            "LLM call succeeded task=%s provider=%s model=%s thinking=%s effort=%s latency_ms=%s",
            route.task_type,
            provider,
            route.model,
            route.thinking or "",
            route.reasoning_effort or "",
            elapsed_ms,
        )
        return _response_content(response.json())
    except Exception as exc:
        elapsed_ms = int((time.perf_counter() - started) * 1000)
        logger.warning(
            "LLM call failed task=%s provider=%s model=%s thinking=%s effort=%s latency_ms=%s error=%s",
            route.task_type,
            provider,
            route.model,
            route.thinking or "",
            route.reasoning_effort or "",
            elapsed_ms,
            type(exc).__name__,
        )
        raise


def get_llm_feedback(scoring_result: dict, word: str, language: str = "Greek") -> str:
    """
    Send phoneme scoring to the configured LLM and get coaching feedback.
    Falls back to a rule-based response if the provider is unavailable.
    """
    score = scoring_result.get("overall_score", 0)
    errors = scoring_result.get("errors", [])
    user_phonemes = scoring_result.get("user_phonemes", [])
    ref_phonemes = scoring_result.get("reference_phonemes", [])

    # Build a concise error description for the prompt
    substitutions = [e for e in errors if e.get("type") == "substitution"]
    deletions = [e for e in errors if e.get("type") == "deletion"]
    insertions = [e for e in errors if e.get("type") == "insertion"]

    error_desc = []
    for e in substitutions[:3]:
        error_desc.append(f"  - Produced [{e['produced']}] instead of [{e['expected']}]")
    for e in deletions[:2]:
        error_desc.append(f"  - Missing sound [{e['expected']}]")
    for e in insertions[:2]:
        error_desc.append(f"  - Extra sound [{e['produced']}]")

    error_text = "\n".join(error_desc) if error_desc else "  - No major errors detected"

    prompt = f"""You are an expert {language} pronunciation coach. Be warm, encouraging, and precise.

The student tried to say: "{word}" ({language})
Target pronunciation (IPA): /{' '.join(ref_phonemes)}/
Student's pronunciation (IPA): /{' '.join(user_phonemes)}/
Score: {score:.0f}%

Specific phoneme issues:
{error_text}

Give feedback in 2-3 sentences:
1. What they got right (if anything)
2. The most important thing to fix — described as a physical mouth/tongue movement
3. One memorable tip or comparison (e.g. "like the 'th' in 'this', not 'think'")

Rules: NO IPA symbols in your response. Plain English only. Be specific and actionable. If score > 85%, be very encouraging."""

    try:
        return call_llm_text(
            prompt,
            max_tokens=200,
            temperature=0.7,
            task_type=LLMTask.QUICK_LESSON_HELP,
        )

    except requests.exceptions.ConnectionError:
        return _fallback_feedback(scoring_result, word, score)
    except Exception as e:
        print(f"[llm_client] Error: {e}")
        return _fallback_feedback(scoring_result, word, score)


def _fallback_feedback(scoring_result: dict, word: str, score: float) -> str:
    """Rule-based feedback when the configured AI provider is unavailable."""
    errors = scoring_result.get("errors", [])
    substitutions = [e for e in errors if e.get("type") == "substitution"]

    if score >= 90:
        return (f"Excellent! Your pronunciation of '{word}' is nearly perfect. "
                "Keep practicing to make it completely natural.")
    elif score >= 70:
        main_error = substitutions[0] if substitutions else None
        if main_error:
            return (f"Good effort on '{word}'! Focus on the [{main_error['expected']}] sound — "
                    f"you're producing [{main_error['produced']}] instead. "
                    "Listen to the reference audio and try to match it exactly.")
        return (f"Good attempt on '{word}'! Score: {score:.0f}%. "
                "Pay attention to each sound and try again.")
    elif score >= 40:
        return (f"Keep practicing '{word}'. Your score is {score:.0f}%. "
                f"There are {len(errors)} phoneme errors to work on. "
                "Try slowing down and pronouncing each syllable clearly.")
    else:
        return (f"'{word}' needs more practice. Score: {score:.0f}%. "
                "Start by listening to the reference pronunciation several times, "
                "then try to match each sound carefully.")
