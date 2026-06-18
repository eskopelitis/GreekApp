"""Unit tests for the LLM coaching client.

We focus on the rule-based fallback (used when LM Studio is unavailable) and on
graceful degradation when the LM Studio HTTP call fails — neither path should
ever raise, and both should return a non-empty, user-facing string.
"""
import logging

import pytest
import requests

from config import settings
from pipeline import llm_client
from pipeline.scorer import score_pronunciation


def _scoring(user, ref):
    return score_pronunciation(user, ref)


# ──────────────────────────────────────────────
# _fallback_feedback (pure, rule-based)
# ──────────────────────────────────────────────

def test_fallback_high_score_is_encouraging():
    msg = llm_client._fallback_feedback(_scoring(["k", "a"], ["k", "a"]), "ναι", 95)
    assert isinstance(msg, str) and msg
    assert "ναι" in msg
    assert "Excellent" in msg


def test_fallback_mid_score_mentions_target_sound():
    scoring = _scoring(["k", "d", "a"], ["k", "t", "a"])
    msg = llm_client._fallback_feedback(scoring, "word", 75)
    assert "[t]" in msg          # expected phoneme surfaced
    assert "[d]" in msg          # produced phoneme surfaced


def test_fallback_low_score_asks_to_listen():
    msg = llm_client._fallback_feedback(_scoring([], ["k", "a", "l"]), "word", 20)
    assert "reference" in msg.lower()


def test_fallback_all_bands_return_nonempty():
    for score in (0, 39, 40, 69, 70, 89, 90, 100):
        msg = llm_client._fallback_feedback(_scoring(["k"], ["k", "a"]), "w", score)
        assert isinstance(msg, str) and msg.strip()


# ──────────────────────────────────────────────
# get_llm_feedback graceful degradation
# ──────────────────────────────────────────────

def test_get_feedback_falls_back_on_connection_error(monkeypatch):
    def boom(*args, **kwargs):
        raise requests.exceptions.ConnectionError("LM Studio down")

    monkeypatch.setattr(llm_client.requests, "post", boom)
    scoring = _scoring(["k", "a"], ["k", "a"])
    msg = llm_client.get_llm_feedback(scoring, "ναι", "Greek")
    assert isinstance(msg, str) and msg
    assert "ναι" in msg  # came from the rule-based fallback


def test_get_feedback_falls_back_on_generic_error(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("unexpected")

    monkeypatch.setattr(llm_client.requests, "post", boom)
    msg = llm_client.get_llm_feedback(_scoring(["k"], ["k", "a"]), "w", "Greek")
    assert isinstance(msg, str) and msg.strip()


def test_get_feedback_uses_llm_response_when_available(monkeypatch):
    class FakeResp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"choices": [{"message": {"content": "  Great job! Round your lips more.  "}}]}

    monkeypatch.setattr(llm_client.requests, "post", lambda *a, **k: FakeResp())
    msg = llm_client.get_llm_feedback(_scoring(["k", "a"], ["k", "a"]), "ναι", "Greek")
    assert msg == "Great job! Round your lips more."


def test_call_llm_text_uses_deepseek_openai_compatible_payload(monkeypatch):
    captured = {}

    monkeypatch.setattr(settings, "llm_provider", "deepseek")
    monkeypatch.setattr(settings, "deepseek_api_key", "test-key")
    monkeypatch.setattr(settings, "deepseek_base_url", "https://api.deepseek.com")
    monkeypatch.setattr(settings, "deepseek_model", "deepseek-v4-pro")
    monkeypatch.setattr(settings, "deepseek_reasoning_effort", "high")
    monkeypatch.setattr(settings, "deepseek_thinking", "enabled")
    monkeypatch.setattr(settings, "deepseek_default_model", "deepseek-v4-pro")
    monkeypatch.setattr(settings, "deepseek_default_reasoning_effort", "high")
    monkeypatch.setattr(settings, "deepseek_thinking_default", "enabled")
    monkeypatch.setattr(settings, "llm_timeout_seconds", 45)

    class FakeResp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"choices": [{"message": {"content": "  ok  "}}]}

    def fake_post(url, headers, json, timeout):
        captured.update({"url": url, "headers": headers, "json": json, "timeout": timeout})
        return FakeResp()

    monkeypatch.setattr(llm_client.requests, "post", fake_post)

    assert llm_client.call_llm_text("Hello", max_tokens=12, temperature=0.2) == "ok"
    assert captured["url"] == "https://api.deepseek.com/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer test-key"
    assert captured["json"]["model"] == "deepseek-v4-pro"
    assert captured["json"]["messages"] == [{"role": "user", "content": "Hello"}]
    assert captured["json"]["reasoning_effort"] == "high"
    assert captured["json"]["thinking"] == {"type": "enabled"}
    assert captured["timeout"] == 45


def test_get_feedback_falls_back_when_deepseek_key_missing(monkeypatch):
    monkeypatch.setattr(settings, "llm_provider", "deepseek")
    monkeypatch.setattr(settings, "deepseek_api_key", "")

    msg = llm_client.get_llm_feedback(_scoring(["k"], ["k", "a"]), "word", "Greek")
    assert isinstance(msg, str) and msg.strip()


def _configure_deepseek_routing(monkeypatch):
    monkeypatch.setattr(settings, "llm_provider", "deepseek")
    monkeypatch.setattr(settings, "deepseek_api_key", "test-key")
    monkeypatch.setattr(settings, "deepseek_base_url", "https://api.deepseek.com")
    monkeypatch.setattr(settings, "deepseek_model", "legacy-model")
    monkeypatch.setattr(settings, "deepseek_model_fast", "fast-model")
    monkeypatch.setattr(settings, "deepseek_model_reasoning", "reasoning-model")
    monkeypatch.setattr(settings, "deepseek_default_model", "default-model")
    monkeypatch.setattr(settings, "deepseek_default_reasoning_effort", "high")
    monkeypatch.setattr(settings, "deepseek_max_reasoning_effort", "max")
    monkeypatch.setattr(settings, "deepseek_thinking_default", "enabled")
    monkeypatch.setattr(settings, "deepseek_fast_thinking", "disabled")
    monkeypatch.setattr(settings, "llm_timeout_seconds", 45)


def _payload_for(monkeypatch, task_type):
    _configure_deepseek_routing(monkeypatch)
    return llm_client._build_chat_payload(
        "Hello",
        max_tokens=12,
        temperature=0.2,
        task_type=task_type,
    )


def test_lesson_generation_uses_max_reasoning(monkeypatch):
    payload, route = _payload_for(monkeypatch, llm_client.LLMTask.LESSON_GENERATION)

    assert route.cache_recommended is True
    assert payload["model"] == "reasoning-model"
    assert payload["thinking"] == {"type": "enabled"}
    assert payload["reasoning_effort"] == "max"
    assert "temperature" not in payload
    assert "top_p" not in payload


@pytest.mark.parametrize(
    "task",
    [
        llm_client.LLMTask.PROGRESS_EVALUATION,
        llm_client.LLMTask.STUDY_NEXT,
        llm_client.LLMTask.REPAIR_GENERATION,
        llm_client.LLMTask.CONVERSATION_FINAL_REPORT,
        llm_client.LLMTask.SONG_ANALYSIS,
    ],
)
def test_high_value_tasks_use_max_reasoning(monkeypatch, task):
    payload, route = _payload_for(monkeypatch, task)

    assert route.timeout_class == "long"
    assert payload["model"] == "reasoning-model"
    assert payload["thinking"] == {"type": "enabled"}
    assert payload["reasoning_effort"] == "max"
    assert "temperature" not in payload


def test_conversation_reply_uses_fast_thinking_disabled(monkeypatch):
    payload, route = _payload_for(monkeypatch, llm_client.LLMTask.CONVERSATION_REPLY)

    assert route.timeout_class == "fast"
    assert payload["model"] == "fast-model"
    assert payload["thinking"] == {"type": "disabled"}
    assert "reasoning_effort" not in payload
    assert payload["temperature"] == 0.2


def test_quick_lesson_help_uses_high_not_max(monkeypatch):
    payload, route = _payload_for(monkeypatch, llm_client.LLMTask.QUICK_LESSON_HELP)

    assert route.timeout_class == "standard"
    assert payload["model"] == "reasoning-model"
    assert payload["thinking"] == {"type": "enabled"}
    assert payload["reasoning_effort"] == "high"
    assert payload["reasoning_effort"] != "max"


def test_reward_message_uses_fast_mode(monkeypatch):
    payload, route = _payload_for(monkeypatch, llm_client.LLMTask.REWARD_MESSAGE)

    assert route.timeout_class == "fast"
    assert payload["model"] == "fast-model"
    assert payload["thinking"] == {"type": "disabled"}
    assert "reasoning_effort" not in payload


def test_unknown_task_type_falls_back_safely(monkeypatch, caplog):
    _configure_deepseek_routing(monkeypatch)

    with caplog.at_level(logging.WARNING, logger=llm_client.__name__):
        payload, route = llm_client._build_chat_payload(
            "Hello",
            max_tokens=12,
            temperature=0.2,
            task_type="not_a_real_task",
        )

    assert route.unknown_task is True
    assert payload["model"] == "default-model"
    assert payload["thinking"] == {"type": "enabled"}
    assert payload["reasoning_effort"] == "high"
    assert "Unknown LLM task_type" in caplog.text


def test_deepseek_model_fallbacks_use_legacy_model(monkeypatch):
    _configure_deepseek_routing(monkeypatch)
    monkeypatch.setattr(settings, "deepseek_model", "legacy-model")
    monkeypatch.setattr(settings, "deepseek_model_fast", "")
    monkeypatch.setattr(settings, "deepseek_model_reasoning", "")

    fast = llm_client.resolve_llm_route(llm_client.LLMTask.CONVERSATION_REPLY)
    reasoning = llm_client.resolve_llm_route(llm_client.LLMTask.LESSON_GENERATION)

    assert fast.model == "legacy-model"
    assert reasoning.model == "legacy-model"


def test_call_llm_text_does_not_return_reasoning_content(monkeypatch):
    _configure_deepseek_routing(monkeypatch)

    class FakeResp:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": "  final answer  ",
                            "reasoning_content": "private chain of thought",
                        }
                    }
                ]
            }

    monkeypatch.setattr(llm_client.requests, "post", lambda *a, **k: FakeResp())

    text = llm_client.call_llm_text(
        "Hello",
        max_tokens=12,
        temperature=0.2,
        task_type=llm_client.LLMTask.LESSON_GENERATION,
    )

    assert text == "final answer"
    assert "private chain of thought" not in text
