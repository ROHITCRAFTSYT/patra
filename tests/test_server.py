import base64

import pytest
from fastapi.testclient import TestClient

from patra import gemini, pipeline, server

PNG = base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"0" * 64).decode()


@pytest.fixture
def client(monkeypatch):
    server.limiter.reset()
    monkeypatch.setattr(gemini, "available", lambda: True)
    return TestClient(server.app)


def test_config_lists_languages_and_samples(client):
    data = client.get("/api/config").json()
    assert {lang["code"] for lang in data["languages"]} >= {"ta", "hi", "en"}
    assert [s["id"] for s in data["samples"]] == ["eb-notice", "digital-arrest", "discharge"]


def test_security_headers_and_strict_csp(client):
    response = client.get("/")
    assert response.status_code == 200
    csp = response.headers["content-security-policy"]
    assert "script-src 'self'" in csp and "unsafe-inline" not in csp
    assert "microphone=(self)" in response.headers["permissions-policy"]


def test_pages_have_no_inline_script_or_style():
    html = (server.WEB / "index.html").read_text(encoding="utf-8")
    assert "<script>" not in html and "<style" not in html and " style=" not in html and " onclick=" not in html


def test_read_calls_pipeline(client, monkeypatch):
    seen = {}

    def fake(image, mime, lang):
        seen.update(mime=mime, lang=lang, size=len(image))
        return {"ok": True}

    monkeypatch.setattr(pipeline, "read_paper", fake)
    response = client.post("/api/read", json={"image": "data:image/png;base64," + PNG, "mime": "image/png", "lang": "hi"})
    assert response.json() == {"ok": True}
    assert seen == {"mime": "image/png", "lang": "hi", "size": 72}


def test_read_rejects_bad_input(client):
    assert client.post("/api/read", json={"image": PNG, "mime": "application/pdf"}).status_code == 415
    assert client.post("/api/read", json={"image": "not base64 at all!!", "mime": "image/png"}).status_code == 422
    assert client.post("/api/read", json={"image": PNG, "mime": "image/png", "lang": "xx"}).status_code == 422


def test_read_without_key_is_503(client, monkeypatch):
    monkeypatch.setattr(gemini, "available", lambda: False)
    assert client.post("/api/read", json={"image": PNG, "mime": "image/png"}).status_code == 503


def test_main_screen_works_without_a_key(client, monkeypatch):
    monkeypatch.setattr(gemini, "available", lambda: False)
    assert client.get("/").status_code == 200
    assert client.get("/api/config").json()["model_ready"] is False
    assert client.get("/healthz").json() == {"ok": True, "version": server.__version__, "gemini": False}
    html = (server.WEB / "index.html").read_text(encoding="utf-8")
    assert 'id="keyNote"' in html and 'data-t="keyNotSet"' in html


def test_docker_compose_publishes_the_app_port():
    compose = (server.HERE.parents[1] / "docker-compose.yml").read_text(encoding="utf-8")
    assert '"8091:8091"' in compose and "required: false" in compose


def test_model_failure_is_a_friendly_502(client, monkeypatch):
    def fail(*a, **k):
        raise gemini.GeminiError("boom")

    monkeypatch.setattr(pipeline, "read_paper", fail)
    response = client.post("/api/read", json={"image": PNG, "mime": "image/png"})
    assert response.status_code == 502
    assert "boom" not in response.text


def test_oversized_body_is_refused(client):
    response = client.post(
        "/api/read", content=b"x", headers={"content-length": str(server.MAX_BODY_BYTES + 1), "content-type": "application/json"}
    )
    assert response.status_code == 413


def test_rate_limit(client, monkeypatch):
    monkeypatch.setattr(pipeline, "read_paper", lambda *a: {"ok": True})
    statuses = [
        client.post("/api/read", json={"image": PNG, "mime": "image/png"}).status_code for _ in range(server.LIMITS["/api/read"] + 1)
    ]
    assert statuses[-1] == 429 and statuses[0] == 200


def test_listen(client, monkeypatch):
    monkeypatch.setattr(gemini, "transcribe", lambda audio, mime, lang: f"{mime}|{lang}")
    response = client.post("/api/listen", json={"audio": PNG, "mime": "audio/webm;codecs=opus", "lang": "ta"})
    assert response.json() == {"transcript": "audio/webm|Tamil"}


def test_correct_falls_back_to_rules_when_model_fails(client, monkeypatch):
    def fail(*a, **k):
        raise gemini.GeminiError("down")

    monkeypatch.setattr(gemini, "generate_json", fail)
    field = {"id": "consumer", "label_en": "Consumer number", "label_local": "Consumer number", "kind": "number_id", "value": "0421"}
    response = client.post("/api/correct", json={"field": field, "utterance": "zero four two two", "lang": "en"})
    assert response.json()["value"] == "0422"
    assert response.json()["status"] == "changed"


def test_reply_to_scam_works_without_key(client, monkeypatch):
    monkeypatch.setattr(gemini, "available", lambda: False)
    body = {"reading": {"scam": {"level": "likely_scam"}}, "utterance": "naan pay pannanuma", "lang": "ta"}
    assert client.post("/api/reply", json=body).json()["blocked_scam"] is True


def test_speak_returns_audio(client, monkeypatch):
    monkeypatch.setattr(gemini, "speak", lambda text, lang: (b"RIFFdata", "audio/wav"))
    response = client.post("/api/speak", json={"text": "வணக்கம்", "lang": "ta"})
    assert response.content == b"RIFFdata"
    assert response.headers["content-type"] == "audio/wav"


def test_pcm_to_wav_header():
    wav = gemini.pcm_to_wav(b"\x00\x00" * 10, 24000)
    assert wav[:4] == b"RIFF" and wav[8:12] == b"WAVE" and len(wav) == 44 + 20


def test_reply_keeps_check_status_and_drops_unclear(client, monkeypatch):
    seen = {}

    def fake(reading, utterance, fields, lang):
        seen["fields"] = [(f["id"], f["status"]) for f in fields]
        return {"ok": True}

    monkeypatch.setattr(pipeline, "reply", fake)
    base = {"label_en": "Consumer", "label_local": "Consumer", "kind": "number_id", "value": "0421"}
    body = {
        "reading": {},
        "utterance": "I paid",
        "lang": "en",
        "fields": [{**base, "id": "a", "status": "confirmed"}, {**base, "id": "b", "value": "99", "status": "unclear"}],
    }
    assert client.post("/api/reply", json=body).json() == {"ok": True}
    assert seen["fields"] == [("a", "confirmed")]
