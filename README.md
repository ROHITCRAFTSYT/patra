# Patra · பத்திரம் · पत्र

**Show me the paper. I'll read it out to you.**

**Live:** [patra-gilt.vercel.app](https://patra-gilt.vercel.app) (try a sample paper, or point your phone camera at one)

Patra is a voice-first assistant for the official papers that land on Indian doorsteps: electricity
disconnection notices, bank letters, court and police notices, hospital discharge summaries, school
circulars. Point the phone camera at the paper and Patra:

1. **Says what it is** in your language: who sent it, what it wants, what you must do, by when, and
   what happens if you don't.
2. **Warns you if it is a fraud.** "Digital arrest" letters, pay-this-UPI-ID demands, OTP requests and
   two-hour threats get a red stamp, a call-1930 button, and no reply option.
3. **Checks every number with you, out loud.** Consumer numbers, amounts and dates are read back digit
   by digit, the way an air-traffic controller reads back a clearance. Say "சரி" or correct it by voice.
4. **Writes your reply.** Speak in your own words, mixing Tamil or Hindi with English if you like.
   Patra drafts a formal letter in English and in your language, quoting every confirmed number
   exactly, and gives you a deadline reminder for your calendar.

Built for the *India Runs on Voice* hackathon (Scaler × Wispr Flow), theme: public infrastructure and
civic services / everyday access for all.

## Why the read-back matters

Speech and vision models are weakest exactly where an official paper is strictest: numbers. While
building Patra we fed Gemini a clean, synthetic Tamil sentence and got back "December **15**" for
"December 5", and a consumer number with its **leading zero dropped**. A letter quoting the wrong
consumer number is worse than no letter. So in Patra:

- the model **reads**, but **code** owns the values: they are normalised in
  [`readback.py`](src/patra/readback.py) and spoken back from code, never paraphrased by a model;
- every id and amount is **checked against the paper's own text**, and anything the paper doesn't
  show is flagged ("I could not find this printed on the paper");
- the drafted letter is **verified after generation**: if an id or confirmed amount is missing or
  altered, Patra adds it verbatim ([`pipeline.py`](src/patra/pipeline.py));
- scam **rules are a floor** under the model's verdict ([`scam.py`](src/patra/scam.py)): an
  official-looking letterhead can't talk the model out of a "digital arrest" warning.

## Languages

Tamil, Hindi and English are tested end to end. Telugu, Kannada, Malayalam, Bengali and Marathi work
through the same models and are labelled **beta** in the app until tested with native speakers.

## How it works

```
photo ──► /api/read ──► Gemini (vision, structured JSON) ──► code: normalise values, check against
                                                              paper text, scam rules floor, deadline
voice ──► /api/listen ─► Gemini transcribe (Tamil/Hindi + English mixed)
reply ──► /api/reply ──► Gemini drafts letter ──► code: quote confirmed ids/amounts verbatim
fix   ──► /api/correct ► "சரி" handled in code; corrections via model, then re-normalised and re-read
say   ──► /api/speak ──► Gemini TTS (browser speech as fallback)
```

FastAPI backend, no-build vanilla JS front end with a strict Content-Security-Policy (no inline code),
WAV encoding in the browser so any phone's recording works. Nothing is stored: photos and voice are
sent to the model to be read, then forgotten, and logs hold no content.

## Run it

With Docker (one command, no key needed to start):

```bash
docker compose up --build          # then open http://localhost:8091
```

Without a key the main screen, language picker and sample papers all load, and the app shows
**"Key not set"**. To read papers and hear Patra speak, copy `.env.example` to `.env`, set
`GEMINI_API_KEY`, and run `docker compose up` again.

Without Docker:

```bash
cp .env.example .env.local        # add GEMINI_API_KEY
python -m uv sync
python -m uv run patra            # http://127.0.0.1:8091
python -m uv run pytest -q        # tests
```

The three sample papers in `src/patra/web/samples/` are **fictional** (made from `samples-src/`):
no real office, person, phone number or UPI ID appears on them.

## Built by voice

Patra is built by voice with [Wispr Flow](https://wisprflow.ai): the builder dictates the prompts to
an AI coding assistant, the review notes and the commit messages. <!-- TODO before submitting: add the
Wispr Insights usage card (words dictated) and a short clip of Flow in use. -->


## Limits

Patra is a prototype. It does not file anything on your behalf, and it can be wrong. Always confirm
important steps with the office itself. For cyber fraud, call **1930** or report at
[cybercrime.gov.in](https://cybercrime.gov.in).

## License

MIT, see [LICENSE](LICENSE).
