"""HTTP API + app. Stateless: nothing a person uploads or says is stored or logged."""

from __future__ import annotations

import base64
import binascii
import json
import logging
import os
import sys
import time
import uuid
from collections import deque
from pathlib import Path
from threading import Lock

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import __version__, gemini, langs, pipeline

HERE = Path(__file__).parent
WEB = HERE / "web"
MAX_BODY_BYTES = 6_000_000
MAX_IMAGE_BYTES = 4_000_000
MAX_AUDIO_BYTES = 3_000_000
IMAGE_TYPES = ("image/jpeg", "image/png", "image/webp")
AUDIO_TYPES = ("audio/wav", "audio/webm", "audio/ogg", "audio/mpeg", "audio/mp4")

SAMPLES = (
    {"id": "eb-notice", "file": "eb-notice.png", "label_en": "Electricity disconnection notice", "lang": "ta"},
    {"id": "digital-arrest", "file": "digital-arrest.png", "label_en": "'Digital arrest' notice (fake)", "lang": "ta"},
    {"id": "discharge", "file": "discharge.png", "label_en": "Hospital discharge summary", "lang": "hi"},
)

CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; "
    "font-src 'self'; connect-src 'self'; worker-src 'self'; manifest-src 'self'; object-src 'none'; base-uri 'none'; "
    "form-action 'self'; frame-ancestors 'none'"
)
SECURITY_HEADERS = {
    "Content-Security-Policy": CSP,
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(self), microphone=(self), geolocation=(), payment=(), usb=()",
    "Cross-Origin-Opener-Policy": "same-origin",
}

log = logging.getLogger("patra")
if not log.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(message)s"))
    log.addHandler(handler)
    log.setLevel(os.environ.get("LOG_LEVEL", "INFO").upper())
    log.propagate = False


class RateLimiter:
    """Sliding one-minute window per client and route, in memory (a brake, not a quota)."""

    WINDOW = 60.0

    def __init__(self) -> None:
        self._hits: dict[tuple[str, str], deque[float]] = {}
        self._lock = Lock()

    def check(self, client: str, route: str, limit: int) -> float:
        now = time.monotonic()
        with self._lock:
            if len(self._hits) > 20_000:
                self._hits = {k: q for k, q in self._hits.items() if q and now - q[-1] < self.WINDOW}
            hits = self._hits.setdefault((client, route), deque())
            while hits and now - hits[0] >= self.WINDOW:
                hits.popleft()
            if len(hits) >= limit:
                return max(1.0, self.WINDOW - (now - hits[0]))
            hits.append(now)
            return 0.0

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


limiter = RateLimiter()
LIMITS = {"/api/read": 10, "/api/listen": 40, "/api/reply": 15, "/api/correct": 40, "/api/speak": 60}


def client_ip(request: Request) -> str:
    real = request.headers.get("x-real-ip")
    if real:
        return real.strip()
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[-1].strip()
    return request.client.host if request.client else "unknown"


app = FastAPI(title="Patra", version=__version__, docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def guard(request: Request, call_next) -> Response:
    """Request id, size and rate limits, security headers, and an access log with no payloads."""
    started = time.perf_counter()
    request_id = uuid.uuid4().hex[:16]
    path = request.url.path
    response: Response | None = None
    if request.method == "POST":
        length = request.headers.get("content-length")
        if length is None or not length.isdigit():
            response = JSONResponse({"detail": "Content-Length is required."}, status_code=411)
        elif int(length) > MAX_BODY_BYTES:
            response = JSONResponse({"detail": "That file is too large."}, status_code=413)
        elif path in LIMITS and (wait := limiter.check(client_ip(request), path, LIMITS[path])):
            response = JSONResponse(
                {"detail": "Too many requests. Try again shortly."}, status_code=429, headers={"Retry-After": str(int(wait))}
            )
    if response is None:
        try:
            response = await call_next(request)
        except Exception:
            log.exception(json.dumps({"event": "unhandled_error", "id": request_id, "path": path}))
            response = JSONResponse({"detail": "Something went wrong on our side.", "request_id": request_id}, status_code=500)
    for name, value in SECURITY_HEADERS.items():
        response.headers.setdefault(name, value)
    if request.headers.get("x-forwarded-proto", request.url.scheme) == "https":
        response.headers.setdefault("Strict-Transport-Security", "max-age=63072000; includeSubDomains")
    response.headers.setdefault("Cache-Control", "no-store" if path.startswith("/api/") else "no-cache")
    response.headers["X-Request-ID"] = request_id
    log.info(
        json.dumps(
            {
                "event": "request",
                "id": request_id,
                "method": request.method,
                "path": path,
                "status": response.status_code,
                "ms": round((time.perf_counter() - started) * 1000),
            }
        )
    )
    return response


def _decode(data: str, limit: int) -> bytes:
    if "," in data[:100] and data.startswith("data:"):
        data = data.split(",", 1)[1]
    try:
        raw = base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(422, "The file could not be read.") from None
    if not raw:
        raise HTTPException(422, "The file is empty.")
    if len(raw) > limit:
        raise HTTPException(413, "That file is too large.")
    return raw


def _need_model() -> None:
    if not gemini.available():
        raise HTTPException(503, "Patra needs a Gemini API key on the server (GEMINI_API_KEY).")


def _model_failed(event: str, exc: Exception) -> HTTPException:
    log.warning(json.dumps({"event": event, "error": type(exc).__name__}))
    return HTTPException(502, "The reading service is busy. Please try again in a moment.")


LangCode = Field("ta", pattern=langs.CODE_PATTERN)


class ReadRequest(BaseModel):
    image: str = Field(min_length=16, max_length=MAX_BODY_BYTES)
    mime: str = Field("image/jpeg", max_length=40)
    lang: str = LangCode


class ListenRequest(BaseModel):
    audio: str = Field(min_length=16, max_length=MAX_BODY_BYTES)
    mime: str = Field("audio/wav", max_length=60)
    lang: str = LangCode


class FieldIn(BaseModel):
    id: str = Field(max_length=60)
    label_en: str = Field(max_length=100)
    label_local: str = Field(max_length=100)
    kind: str = Field(pattern="^(number_id|amount|date|phone|name|text)$")
    value: str = Field(max_length=200)
    source: str = Field("paper", pattern="^(paper|you)$")
    on_paper: bool | None = None
    status: str = Field("unchecked", pattern="^(unchecked|confirmed|changed|unclear)$")


def _field(field: FieldIn, lang: str) -> dict | None:
    """Rebuild a field from the client in code (never trust its readback text), keeping its check status."""
    built = pipeline.make_field(field.model_dump(), lang)
    return None if built is None else {**built, "id": field.id, "on_paper": field.on_paper, "status": field.status}


class ScamIn(BaseModel):
    level: str = Field("no_signs", pattern="^(no_signs|suspicious|likely_scam)$")


class ReadingIn(BaseModel):
    doc_type: str = Field("other", max_length=40)
    title_en: str = Field("", max_length=300)
    sender: str = Field("", max_length=300)
    summary_en: str = Field("", max_length=3000)
    deadline: str = Field("", max_length=20)
    official_contact: str = Field("", max_length=300)
    full_text: str = Field("", max_length=8000)
    scam: ScamIn = ScamIn()


class ReplyRequest(BaseModel):
    reading: ReadingIn
    utterance: str = Field(min_length=1, max_length=2000)
    fields: list[FieldIn] = Field(default_factory=list, max_length=12)
    lang: str = LangCode


class CorrectRequest(BaseModel):
    field: FieldIn
    utterance: str = Field(min_length=1, max_length=500)
    lang: str = LangCode


class SpeakRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1500)
    lang: str = LangCode


@app.get("/healthz")
def healthz() -> dict:
    return {"ok": True, "version": __version__, "gemini": gemini.available()}


@app.get("/api/config")
def config() -> dict:
    return {"languages": langs.public(), "samples": list(SAMPLES), "model_ready": gemini.available(), "helpline": "1930"}


@app.post("/api/read")
def read(request: ReadRequest) -> dict:
    if request.mime not in IMAGE_TYPES:
        raise HTTPException(415, "Send a photo (JPEG, PNG or WebP).")
    image = _decode(request.image, MAX_IMAGE_BYTES)
    _need_model()
    try:
        return pipeline.read_paper(image, request.mime, request.lang)
    except gemini.GeminiError as exc:
        raise _model_failed("read_failed", exc) from None


@app.post("/api/listen")
def listen(request: ListenRequest) -> dict:
    mime = request.mime.split(";")[0].strip()
    if mime not in AUDIO_TYPES:
        raise HTTPException(415, "Unsupported audio format.")
    audio = _decode(request.audio, MAX_AUDIO_BYTES)
    _need_model()
    try:
        return {"transcript": gemini.transcribe(audio, mime, langs.get(request.lang).name)}
    except gemini.GeminiError as exc:
        raise _model_failed("listen_failed", exc) from None


@app.post("/api/reply")
def reply(request: ReplyRequest) -> dict:
    reading = request.reading.model_dump()
    fields = [f for f in (_field(x, request.lang) for x in request.fields) if f and f["status"] != "unclear"]
    if reading["scam"]["level"] != "likely_scam":
        _need_model()
    try:
        return pipeline.reply(reading, request.utterance, fields, request.lang)
    except gemini.GeminiError as exc:
        raise _model_failed("reply_failed", exc) from None


@app.post("/api/correct")
def correct(request: CorrectRequest) -> dict:
    field = pipeline.make_field(request.field.model_dump(), request.lang)
    if field is None:
        raise HTTPException(422, "The value is empty.")
    field = {**field, "id": request.field.id, "on_paper": request.field.on_paper}
    try:
        return pipeline.correct(field, request.utterance, request.lang)
    except gemini.GeminiError:
        return pipeline.correct(field, request.utterance, request.lang, use_model=False)


@app.post("/api/speak")
def speak(request: SpeakRequest) -> Response:
    _need_model()
    try:
        audio, mime = gemini.speak(request.text, langs.get(request.lang).name)
    except gemini.GeminiError as exc:
        raise _model_failed("speak_failed", exc) from None
    return Response(audio, media_type=mime, headers={"Cache-Control": "no-store"})


@app.get("/")
def index() -> FileResponse:
    return FileResponse(WEB / "index.html")


app.mount("/", StaticFiles(directory=WEB), name="web")


def load_env_file(path: Path) -> None:
    """Local development only: read KEY=value lines into the environment (existing values win)."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and key and not key.startswith("#"):
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def main() -> None:
    load_env_file(Path.cwd() / ".env.local")
    load_env_file(HERE.parents[1] / ".env.local")
    uvicorn.run(
        app,
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "8091")),
        access_log=False,
        proxy_headers=False,
        server_header=False,
    )


if __name__ == "__main__":
    main()
