<p align="center">
  <a href="https://patra-gilt.vercel.app"><img src="docs/hero.png" alt="Patra: Show me the paper. I'll read it out to you." width="100%"></a>
</p>

<h1 align="center">Patra · பத்திரம் · पत्र</h1>

<p align="center"><b>Show me the paper. I'll read it out to you.</b><br>
A voice-first assistant for the official papers that land on Indian doorsteps.</p>

<p align="center">
  <a href="https://patra-gilt.vercel.app"><img alt="Live demo" src="https://img.shields.io/badge/live-patra--gilt.vercel.app-1f3a5f?style=for-the-badge"></a>
  <a href="docs/Patra-pitch-deck.pdf"><img alt="Pitch deck PDF" src="https://img.shields.io/badge/pitch%20deck-PDF-b3261e?style=for-the-badge"></a>
</p>
<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-1f3a5f">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-backend-23704a">
  <img alt="Vanilla JS" src="https://img.shields.io/badge/front%20end-vanilla%20JS%2C%20no%20build-b3261e">
  <img alt="Gemini" src="https://img.shields.io/badge/Gemini-vision%20%C2%B7%20speech%20%C2%B7%20TTS-4a6283">
  <img alt="Docker" src="https://img.shields.io/badge/docker%20compose-up-1f3a5f">
  <img alt="Tests" src="https://img.shields.io/badge/tests-88%20passing-23704a">
  <a href="LICENSE"><img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-b3261e"></a>
</p>

---

Electricity disconnection notices, bank and KYC letters, court and police notices, hospital discharge
summaries, school circulars: they arrive in English or formal government language, and millions of
people can't read them. Today they ask a relative, pay an agent, or put the paper aside and miss the
date. Fraudsters forge exactly these papers.

**Point the phone camera at the paper. Everything after that happens by voice, in your language.**

<table>
<tr>
<td width="58%" valign="top">

### What Patra does

1. **Explains it.** Who sent it, what it wants, by when, and what happens if you wait, spoken in
   Tamil, Hindi or English, with a "days left" count.
2. **Warns you.** "Digital arrest" letters, pay-this-UPI-ID demands, OTP requests and two-hour threats
   get a red **FRAUD?** stamp, a *Call 1930* button, and no reply option.
3. **Checks every number with you, out loud.** Consumer numbers, amounts and dates are read back
   digit by digit, the way an air-traffic controller reads back a clearance. Say "சரி" or correct it
   by voice.
4. **Writes the reply.** Speak in your own words, mixing Tamil or Hindi with English. Patra drafts a
   formal letter in English and in your language that quotes every confirmed number exactly, then
   offers a calendar reminder and a WhatsApp share.

> In the GIF the reply is typed into the box the microphone fills, so it can be recorded
> silently. On a phone you tap **Tap and speak** and say it.

</td>
<td width="42%" align="center" valign="top">
<img src="docs/demo.gif" alt="Patra on a phone: picking a sample electricity notice, hearing it explained, checking the numbers, writing a reply letter, then a fake digital-arrest notice getting a fraud stamp" width="300">
<br><sub>The live site on a phone, in English, with the fictional samples.</sub>
</td>
</tr>
</table>

## Screens

<table>
<tr>
<td align="center"><img src="docs/screens/ta-reading.jpg" alt="A disconnection notice explained in Tamil with 8 days left" width="200"></td>
<td align="center"><img src="docs/screens/ta-numbers.jpg" alt="Numbers on the notice read back one by one in Tamil" width="200"></td>
<td align="center"><img src="docs/screens/en-letter.jpg" alt="A drafted reply letter quoting the reference and consumer numbers" width="200"></td>
<td align="center"><img src="docs/screens/en-scam.jpg" alt="A fake digital-arrest notice with a red FRAUD? stamp" width="200"></td>
</tr>
<tr>
<td align="center"><sub><b>Explains</b> the notice in Tamil<br>and counts the days left</sub></td>
<td align="center"><sub><b>Reads back</b> each number:<br>tap Right, or say the fix</sub></td>
<td align="center"><sub><b>Writes</b> the reply, quoting<br>confirmed numbers verbatim</sub></td>
<td align="center"><sub><b>Stamps</b> the fake notice<br>and offers Call 1930</sub></td>
</tr>
</table>

All three sample papers are **fictional**: no real office, person, phone number or UPI ID appears on them.

## Why the read-back matters

Speech and vision models are weakest exactly where an official paper is strictest: numbers. While
building Patra we fed Gemini a clean, synthetic Tamil sentence and got back "December **15**" for
"December 5", and a consumer number with its **leading zero dropped**. A letter quoting the wrong
consumer number is worse than no letter.

So the model **reads**, but **code owns the values**:

| Layer | What it guarantees | Where |
|---|---|---|
| Normalise and read back | Ids, amounts and dates are cleaned up and spoken back by code, digit by digit, never paraphrased by a model | [`readback.py`](src/patra/readback.py) |
| Checked against the paper | Every id and amount is looked up in the paper's own text; anything not printed is flagged | [`pipeline.py`](src/patra/pipeline.py) |
| "Yes" in code | "சரி", "हाँ", "right" confirm a value without a model call; corrections are re-normalised and read back again | [`readback.py`](src/patra/readback.py) |
| Letter verified after writing | If a confirmed id or amount is missing or altered in the draft, Patra adds it verbatim | [`pipeline.py`](src/patra/pipeline.py) |
| Fraud rules as a floor | Rule hits can only raise the model's fraud verdict, never lower it; genuine "never share your OTP" footers don't trigger | [`scam.py`](src/patra/scam.py) |

## Architecture

```mermaid
flowchart TB
    IN["<b>Phone browser</b><br/>photo · voice · spoken reply"]
    API["<b>FastAPI</b>: /api/read · /api/listen · /api/correct · /api/reply · /api/speak<br/>size + rate limits · strict CSP · nothing stored"]

    subgraph GEMINI["Google Gemini: reads, listens, speaks"]
        direction LR
        VIS["gemini-3.5-flash<br/>(flash-lite fallback)<br/>photo → JSON fields · letter"]
        STT["gemini-3.5-transcribe<br/>Tamil/Hindi mixed with English"]
        TTS["gemini-3.8 TTS<br/>Patra's voice"]
    end

    subgraph CODE["Deterministic code, no AI: owns the values"]
        direction LR
        PL["pipeline.py<br/>find each value on the paper<br/>deadline · letter refs"]
        RB["readback.py<br/>normalise · digit read-back<br/>'yes' detection"]
        SC["scam.py<br/>fraud rules floor"]
    end

    OUT["<b>Phone</b>: spoken explanation · days left · numbers read back<br/>FRAUD? stamp + Call 1930 · letter · .ics reminder · WhatsApp share"]

    IN --> API --> GEMINI
    VIS --> PL
    STT --> RB
    PL --> SC
    CODE --> OUT
    TTS -- "browser voice if it fails" --> OUT

    classDef ink fill:#1f3a5f,color:#fbf6ea,stroke:#1f3a5f
    classDef code fill:#dcefe3,color:#1f3a5f,stroke:#23704a
    classDef model fill:#d9e6f1,color:#1f3a5f,stroke:#4a6283
    class IN,API,OUT ink
    class PL,RB,SC code
    class VIS,STT,TTS model
```

One paper, start to finish:

```mermaid
sequenceDiagram
    autonumber
    actor P as Person
    participant A as Patra (browser)
    participant S as FastAPI
    participant G as Gemini
    P->>A: Photo of the paper
    A->>S: /api/read (image + language)
    S->>G: Read it into fields (JSON schema)
    G-->>S: Kind, sender, ask, deadline, ids, amounts
    S->>S: Normalise values, find them on the paper, apply fraud rules
    S-->>A: Explanation + fields + fraud level
    A->>P: Speaks the explanation, shows days left
    loop Each number
        A->>P: Reads it back digit by digit
        P->>A: "சரி" or the correct number by voice
    end
    P->>A: Says the reply in their own words
    A->>S: /api/reply (transcript + confirmed fields)
    S->>G: Draft a formal letter (English + local language)
    S->>S: Re-insert any confirmed id or amount the draft dropped
    S-->>A: Letter, next step, reminder date
```

Nothing is stored: photos and voice are sent to the model to be read, then forgotten, and logs hold no
content. Model names are settings (`GEMINI_MODEL`, `GEMINI_FALLBACK_MODEL`, `GEMINI_TRANSCRIBE_MODEL`,
`GEMINI_TTS_MODEL`), so switching to a cheaper model is one change.

## Languages

| Language | Status |
|---|---|
| Tamil · தமிழ் | Tested end to end |
| Hindi · हिन्दी | Tested end to end |
| English | Tested end to end |
| Telugu, Kannada, Malayalam, Bengali, Marathi | Same models; labelled **beta** in the app until native speakers test them |

## Run it

**With Docker** (one command, no key needed to start):

```bash
docker compose up --build          # then open http://localhost:8091
```

Without a key the main screen, language picker and sample papers all load, and the app shows
**"Key not set"**. To read papers and hear Patra speak, copy `.env.example` to `.env`, set
`GEMINI_API_KEY`, and run `docker compose up` again.

**Without Docker:**

```bash
cp .env.example .env.local        # add GEMINI_API_KEY
python -m uv sync
python -m uv run patra            # http://127.0.0.1:8091
python -m uv run pytest -q        # 88 tests
```

## API

| Endpoint | Does |
|---|---|
| `GET /healthz` | Liveness check (used by the Docker healthcheck) |
| `GET /api/config` | Languages, sample papers, and whether a model key is set |
| `POST /api/read` | Photo → explanation, fields to check, deadline, fraud verdict |
| `POST /api/listen` | Voice → transcript (mixed languages) |
| `POST /api/correct` | Spoken correction for one field → normalised value + new read-back |
| `POST /api/reply` | Spoken reply + confirmed fields → letter in English and the local language |
| `POST /api/speak` | Text → Patra's voice (the browser's own voice takes over if this fails) |

## Project layout

```
patra/
├── src/patra/
│   ├── server.py      FastAPI app, routes, CSP headers, size and rate limits
│   ├── gemini.py      Gemini calls: retry, timeout, fallback model
│   ├── schema.py      JSON schemas and prompts for read / reply / correct
│   ├── pipeline.py    Shapes model output: checks values against the paper, letter refs, deadlines
│   ├── readback.py    Normalises ids, amounts, dates; digit-by-digit read-back; "yes" detection
│   ├── scam.py        Fraud rules that sit under the model's verdict
│   ├── langs.py       Supported languages and their tested status
│   └── web/           index.html, app.js, app.css, fictional sample papers
├── tests/             88 pytest tests (pipeline, read-back, scam rules, server, Gemini client)
├── docs/              README images, demo GIF, pitch deck PDF
├── Dockerfile         python:3.12-slim, non-root user, healthcheck
└── docker-compose.yml Port 8091, optional .env
```

## Tech stack

| Part | Choice | Why |
|---|---|---|
| Backend | Python 3.11+, FastAPI, httpx, uvicorn | Small, typed, easy to test |
| Front end | Plain HTML, CSS and JS, no build step | Loads fast on cheap phones and slow data |
| Models | Gemini flash (vision + JSON), Gemini transcribe, Gemini TTS | One provider for reading, listening and speaking |
| Safety | Deterministic Python rules and checks | Numbers and fraud warnings never depend on the model |
| Hosting | Vercel today; any Docker host | `docker compose up` runs it anywhere |
| Quality | pytest, ruff | 88 tests, lint clean |

## Built by voice

Patra is voice first for the people who use it, and [Wispr Flow](https://wisprflow.ai) is the dictation
tool on the building side: our Round 1 idea was spoken into Flow, not typed. Wispr Flow has no public API, so it
is the building tool, not part of the app; in Patra, listening and speaking use Gemini.
<!-- TODO before submitting: add the Wispr Insights usage card (words dictated) and a short clip of Flow in use. -->

Built for the *India Runs on Voice* hackathon (Scaler × Wispr Flow), theme: public infrastructure and
civic services / everyday access for all.

## Limits

Patra is a prototype. It does not file anything on your behalf, and it can be wrong. Always confirm
important steps with the office itself. For cyber fraud, call **1930** or report at
[cybercrime.gov.in](https://cybercrime.gov.in).

## License

MIT, see [LICENSE](LICENSE).
