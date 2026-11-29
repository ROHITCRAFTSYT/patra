"""Gemini over REST: structured reading, speech-to-text and text-to-speech.

Every call retries briefly on overload, then falls back to a second model. Nothing a person
uploads is logged or stored; only error types are logged.
"""

from __future__ import annotations

import base64
import json
import os
import time
from collections import OrderedDict
from collections.abc import Hashable
from threading import Lock
from typing import Any

import httpx

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
RETRYABLE = {429, 500, 502, 503, 504}
RETRY_DELAYS = (1.5, 3.0)
TEXT_TIMEOUT = httpx.Timeout(45.0, connect=10.0)
# The primary model occasionally stalls for 40 s+. Give it this long, then let the fallback answer.
FIRST_TRY_SECONDS = 25.0
AUDIO_TIMEOUT = httpx.Timeout(40.0, connect=10.0)
TTS_VOICE = "Kore"


class GeminiError(RuntimeError):
    """The model could not be reached or gave an unusable answer."""


def available() -> bool:
    return bool(_key())


def _key() -> str:
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""


def text_models() -> list[str]:
    primary = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
    fallback = os.environ.get("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash-lite")
    return [primary] if not fallback or fallback == primary else [primary, fallback]


def transcribe_models() -> list[str]:
    # The dedicated transcriber is the most accurate on Tamil/Hindi numbers; flash is the fallback.
    return [os.environ.get("GEMINI_TRANSCRIBE_MODEL", "gemini-3.5-transcribe"), text_models()[0]]


def tts_models() -> list[str]:
    return [os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-lite-tts"), "gemini-3.8-flash-tts"]


def _post(models: list[str], build_body, timeout: httpx.Timeout, first_try: float | None = None) -> dict:
    """POST to the first model that answers. `build_body(model)` lets the body differ per model."""
    last: Exception | None = None
    for index, model in enumerate(models):
        model_timeout = httpx.Timeout(first_try, connect=10.0) if first_try and index == 0 and len(models) > 1 else timeout
        for delay in (0.0, *RETRY_DELAYS):
            if delay:
                time.sleep(delay)
            try:
                response = httpx.post(
                    API.format(model=model), headers={"x-goog-api-key": _key()}, json=build_body(model), timeout=model_timeout
                )
            except httpx.TimeoutException as exc:
                last = exc
                break  # a hung model rarely recovers in seconds: try the next one
            except httpx.HTTPError as exc:
                last = exc
                continue
            if response.status_code in RETRYABLE:
                last = GeminiError(f"{model} returned {response.status_code}")
                continue
            if response.status_code >= 400:
                last = GeminiError(f"{model} returned {response.status_code}")
                break  # bad request for this model (e.g. unsupported option): try the next one
            try:
                data = response.json()
            except ValueError:
                last = GeminiError(f"{model} returned a body that is not JSON")
                break
            if isinstance(data, dict) and data.get("candidates"):
                return data
            last = GeminiError(f"{model} returned no candidates")
            break
    raise GeminiError(str(last) if last else "no model available")


def _parts_text(data: dict) -> str:
    parts = data["candidates"][0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))


def generate_json(system: str, parts: list[dict], schema: dict, temperature: float = 0.2) -> dict:
    def body(model: str) -> dict:
        config: dict = {"temperature": temperature, "responseMimeType": "application/json", "responseSchema": schema}
        if "lite" not in model:
            config["thinkingConfig"] = {"thinkingLevel": "low"}
        return {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": parts}],
            "generationConfig": config,
        }

    text = _parts_text(_post(text_models(), body, TEXT_TIMEOUT, FIRST_TRY_SECONDS))
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise GeminiError("model returned invalid JSON") from exc


def image_part(data: bytes, mime: str) -> dict:
    return {"inlineData": {"mimeType": mime, "data": base64.b64encode(data).decode()}}


def transcribe(audio: bytes, mime: str, lang_name: str) -> str:
    hint = (
        f"Transcribe this speech exactly. The speaker talks {lang_name}, maybe mixed with English words. "
        f"Write {lang_name} words in {lang_name} script and English words in English. Write numbers as digits. "
        "Output only the transcript."
    )

    def body(model: str) -> dict:
        return {
            "contents": [
                {"role": "user", "parts": [{"inlineData": {"mimeType": mime, "data": base64.b64encode(audio).decode()}}, {"text": hint}]}
            ]
        }

    return _parts_text(_post(transcribe_models(), body, AUDIO_TIMEOUT)).strip()


class LruCache:
    """Small thread-safe in-memory LRU: a replayed sentence or a re-read photo costs nothing."""

    def __init__(self, size: int = 64) -> None:
        self._items: OrderedDict[Hashable, Any] = OrderedDict()
        self._size = size
        self._lock = Lock()

    def get(self, key: Hashable) -> Any | None:
        with self._lock:
            if key in self._items:
                self._items.move_to_end(key)
                return self._items[key]
            return None

    def put(self, key: Hashable, value: Any) -> None:
        with self._lock:
            self._items[key] = value
            self._items.move_to_end(key)
            while len(self._items) > self._size:
                self._items.popitem(last=False)


tts_cache = LruCache()


def speak(text: str, lang_name: str) -> tuple[bytes, str]:
    """Spoken audio for `text`. Returns (bytes, mime type).

    The TTS models read the text field as a verbatim transcript and detect the language
    themselves, so it carries only the words to say: any instruction in it gets spoken aloud.
    """
    key = (lang_name, text)
    cached = tts_cache.get(key)
    if cached:
        return cached

    def body(model: str) -> dict:
        return {
            "contents": [{"role": "user", "parts": [{"text": text}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": TTS_VOICE}}},
            },
        }

    data = _post(tts_models(), body, AUDIO_TIMEOUT)
    for part in data["candidates"][0].get("content", {}).get("parts", []):
        inline = part.get("inlineData")
        if inline:
            audio = base64.b64decode(inline["data"])
            mime = inline.get("mimeType", "audio/wav")
            if mime.startswith("audio/L16") or mime.startswith("audio/pcm"):
                audio, mime = pcm_to_wav(audio, _rate(mime)), "audio/wav"
            tts_cache.put(key, (audio, mime))
            return audio, mime
    raise GeminiError("no audio in the answer")


def _rate(mime: str) -> int:
    for piece in mime.split(";"):
        if piece.strip().startswith("rate="):
            return int(piece.split("=")[1])
    return 24000


def pcm_to_wav(pcm: bytes, rate: int = 24000) -> bytes:
    """Wrap 16-bit mono PCM in a WAV header so every browser can play it."""
    import struct

    header = b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
    return header + b"data" + struct.pack("<I", len(pcm)) + pcm
