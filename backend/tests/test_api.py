"""API-level tests using FastAPI's TestClient.

The headline test here is `test_analyze_accepts_multipart_form` — a regression
test for the bug where `/api/analyze` declared its text fields with `Body(...)`
instead of `Form(...)`, which made every multipart upload from the browser fail
with HTTP 422. The heavy ML / network pieces are stubbed so the test is fast and
deterministic; we are verifying the request/response contract, not the model.
"""
import io
import wave

import pytest
from fastapi.testclient import TestClient

import database
import main
from config import settings


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Isolate the DB the endpoint writes to.
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "api_test.db"))
    database.init_db()
    return TestClient(main.app)


# ──────────────────────────────────────────────
# Curriculum endpoints (what enables the record button on the frontend)
# ──────────────────────────────────────────────

def test_vocabulary_endpoint_returns_categories(client):
    resp = client.get("/api/vocabulary")
    assert resp.status_code == 200
    data = resp.json()
    assert "greetings" in data
    assert isinstance(data["greetings"], list)
    # The frontend reads `.greek` / `.ipa` off each word.
    first = data["greetings"][0]
    assert "greek" in first and "ipa" in first


def test_vocabulary_category_404(client):
    assert client.get("/api/vocabulary/not_a_category").status_code == 404


def test_health_endpoint(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "lm_studio" in body and "espeak_ng" in body
    assert "tts" in body and "piper" in body["tts"]


def test_tts_piper_returns_valid_reference_wav_when_available(client):
    from pipeline.speaker import get_tts_status

    if not get_tts_status()["piper"]["available"]:
        pytest.skip("Piper binary/voice files are not installed")

    resp = client.post("/api/tts", json={"text": "γεια", "engine": "piper"})

    assert resp.status_code == 200, resp.text
    assert resp.headers["content-type"].startswith("audio/wav")
    assert resp.content.startswith(b"RIFF")

    with wave.open(io.BytesIO(resp.content), "rb") as wav:
        duration = wav.getnframes() / wav.getframerate()
        assert wav.getframerate() == 16000
        # Natural-rate, silence-trimmed reference clip for a short word.
        assert 0.3 <= duration <= 2.5


# ──────────────────────────────────────────────
# /api/analyze — multipart regression test
# ──────────────────────────────────────────────

def test_analyze_accepts_multipart_form(client, monkeypatch):
    # Stub the heavy pipeline so no torch/espeak/LM Studio is needed.
    monkeypatch.setattr("pipeline.phoneme_extractor.extract_phonemes",
                        lambda path: ["n", "e"])
    monkeypatch.setattr("pipeline.reference.get_reference_phonemes",
                        lambda word, language="el": ["n", "e"])
    monkeypatch.setattr("pipeline.transcriber.transcribe",
                        lambda path, language="el", initial_prompt=None, fast=False: {"transcript": "ναι"})

    # Filename ends in .wav so the endpoint skips the ffmpeg conversion branch.
    files = {"audio": ("rec.wav", io.BytesIO(b"RIFFfake-wav-bytes"), "audio/wav")}
    form = {"word": "ναι", "word_ipa": "n e", "category": "greetings", "language": "el"}

    resp = client.post("/api/analyze", files=files, data=form)

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["word"] == "ναι"
    assert body["score"] == 100.0
    assert body["user_phonemes"] == ["n", "e"]
    assert body["reference_phonemes"] == ["n", "e"]
    assert body["feedback"]
    assert body["feedback_pending"] is True
    assert body["heard"] == "ναι"
    assert body["errors"] == []
    assert body["stress_coach"]["available"] is True
    assert body["stress_coach"]["audio_stress_detected"] is False


def test_analyze_missing_audio_is_422(client):
    # No file part -> FastAPI validation error (not a 500).
    resp = client.post("/api/analyze", data={"word": "ναι"})
    assert resp.status_code == 422


def test_analyze_uses_ipa_fallback_when_no_reference(client, monkeypatch):
    # eSpeak unavailable -> reference comes from the supplied word_ipa.
    monkeypatch.setattr("pipeline.phoneme_extractor.extract_phonemes",
                        lambda path: ["k", "a"])
    monkeypatch.setattr("pipeline.reference.get_reference_phonemes",
                        lambda word, language="el": [])
    monkeypatch.setattr("pipeline.llm_client.get_llm_feedback",
                        lambda scoring, word, language="Greek": "ok")
    monkeypatch.setattr("pipeline.transcriber.transcribe",
                        lambda path, language="el": {"transcript": ""})

    files = {"audio": ("rec.wav", io.BytesIO(b"x"), "audio/wav")}
    form = {"word": "κα", "word_ipa": "k a", "category": "greetings", "language": "el"}
    resp = client.post("/api/analyze", files=files, data=form)

    assert resp.status_code == 200, resp.text
    assert resp.json()["reference_phonemes"] == ["k", "a"]


# ──────────────────────────────────────────────
# Tutor endpoints
# ──────────────────────────────────────────────

def test_tutor_generate_saves_structured_practice(client, monkeypatch):
    lesson = {
        "title": "Cafe Drill",
        "level": "A1",
        "focus": "ordering coffee",
        "estimated_minutes": 15,
        "target_categories": ["food"],
        "skills": ["speaking"],
        "rationale": "Food is useful.",
        "new_words": [{"greek": "καφές", "english": "coffee", "ipa": "ka'fes"}],
        "review_words": [],
        "drills": [{"type": "recall", "title": "Recall", "instructions": "Say it.", "items": [{"greek": "καφές"}]}],
        "success_criteria": ["Say καφές."],
        "tutor_notes": "Use a natural rhythm.",
        "source": "local_lm",
    }
    monkeypatch.setattr(
        "pipeline.practice_generator.generate_practice_lesson",
        lambda **kwargs: lesson,
    )

    resp = client.post("/api/tutor/generate", json={
        "request": "practice ordering coffee",
        "category": "food",
        "skill": "speaking",
        "difficulty": "beginner",
        "minutes": 15,
        "save": True,
    })

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["lesson"]["title"] == "Cafe Drill"
    assert body["practice"]["id"] > 0

    listed = client.get("/api/tutor/practices").json()
    assert listed[0]["title"] == "Cafe Drill"


def test_tutor_recommend_endpoint(client, monkeypatch):
    monkeypatch.setattr(
        "pipeline.practice_generator.recommend_next_steps",
        lambda **kwargs: {
            "summary": "Review food next.",
            "recommended_focus": "food",
            "recommended_minutes": 15,
            "recommendations": [{
                "title": "Food Recall",
                "category": "food",
                "skill": "speaking",
                "priority": "high",
                "reason": "Weak category.",
                "action": "Generate food practice.",
            }],
            "evidence": {"due_count": 0},
            "source": "local_lm",
        },
    )

    resp = client.post("/api/tutor/recommend")
    assert resp.status_code == 200
    assert resp.json()["recommended_focus"] == "food"


def test_tutor_complete_generated_practice(client, monkeypatch):
    monkeypatch.setattr(
        "pipeline.practice_generator.generate_practice_lesson",
        lambda **kwargs: {
            "title": "Quick Drill",
            "estimated_minutes": 5,
            "drills": [{"type": "recall", "title": "Recall", "instructions": "Say it.", "items": []}],
            "source": "fallback",
        },
    )
    created = client.post("/api/tutor/generate", json={"request": "quick"}).json()["practice"]

    resp = client.post(f"/api/tutor/practices/{created['id']}/complete")

    assert resp.status_code == 200
    assert resp.json()["completed"] is True


def test_tutor_context_shape(client):
    resp = client.get("/api/tutor/context")
    assert resp.status_code == 200
    body = resp.json()
    assert "progress" in body
    assert "due_words" in body
    assert "generated_practices" in body
    assert "categories" in body
