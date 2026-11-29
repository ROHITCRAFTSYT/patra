import httpx
import pytest

from patra import gemini


class FakeResponse:
    def __init__(self, status: int, payload: dict | None = None):
        self.status_code = status
        self._payload = payload or {}

    def json(self) -> dict:
        return self._payload


OK = {"candidates": [{"content": {"parts": [{"text": '{"a": 1}'}]}}]}


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(gemini.time, "sleep", lambda s: None)


def test_slow_primary_falls_back_with_a_short_first_timeout(monkeypatch):
    calls = []

    def fake_post(url, headers, json, timeout):
        calls.append((url.split("/models/")[1].split(":")[0], timeout.read))
        if len(calls) == 1:
            raise httpx.ReadTimeout("slow")
        return FakeResponse(200, OK)

    monkeypatch.setattr(gemini.httpx, "post", fake_post)
    assert gemini._post(["primary", "fallback"], lambda m: {}, gemini.TEXT_TIMEOUT, 25.0) == OK
    assert calls == [("primary", 25.0), ("fallback", 45.0)]


def test_overload_is_retried_then_falls_back(monkeypatch):
    statuses = iter([503, 503, 503, 200])
    monkeypatch.setattr(gemini.httpx, "post", lambda *a, **k: FakeResponse(next(statuses), OK))
    assert gemini._post(["a", "b"], lambda m: {}, gemini.TEXT_TIMEOUT) == OK


def test_bad_request_on_every_model_raises(monkeypatch):
    monkeypatch.setattr(gemini.httpx, "post", lambda *a, **k: FakeResponse(400))
    with pytest.raises(gemini.GeminiError):
        gemini._post(["a", "b"], lambda m: {}, gemini.TEXT_TIMEOUT)


def test_generate_json_parses_and_skips_thoughts(monkeypatch):
    payload = {"candidates": [{"content": {"parts": [{"text": "thinking", "thought": True}, {"text": '{"x": 2}'}]}}]}
    monkeypatch.setattr(gemini.httpx, "post", lambda *a, **k: FakeResponse(200, payload))
    assert gemini.generate_json("sys", [{"text": "hi"}], {"type": "object"}) == {"x": 2}


def test_speak_caches(monkeypatch):
    gemini.tts_cache = gemini.LruCache()
    payload = {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "audio/L16;rate=24000", "data": "AAAA"}}]}}]}
    calls = []
    monkeypatch.setattr(gemini.httpx, "post", lambda *a, **k: calls.append(1) or FakeResponse(200, payload))
    first = gemini.speak("hello", "English")
    second = gemini.speak("hello", "English")
    assert first == second and first[1] == "audio/wav" and first[0][:4] == b"RIFF"
    assert len(calls) == 1


def test_speak_sends_only_the_words_to_say(monkeypatch):
    # Gemini 3.8 TTS reads the text field verbatim, so any instruction in it is spoken aloud.
    gemini.tts_cache = gemini.LruCache()
    payload = {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "audio/wav", "data": "AAAA"}}]}}]}
    sent = []

    def fake_post(url, headers, json, timeout):
        sent.append(json)
        return FakeResponse(200, payload)

    monkeypatch.setattr(gemini.httpx, "post", fake_post)
    gemini.speak("நுகர்வோர் எண்: பூஜ்யம் நான்கு", "Tamil")
    assert sent[0]["contents"][0]["parts"] == [{"text": "நுகர்வோர் எண்: பூஜ்யம் நான்கு"}]
