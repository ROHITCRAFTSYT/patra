"""Read a paper, answer it, and correct values: the model drafts, code checks.

The model is good at understanding a messy photo and a mixed-language sentence. It is not
trusted with the values that matter. Those are normalised in code, checked against the
paper's own text, read back to the person, and quoted verbatim in any letter.
"""

from __future__ import annotations

import hashlib
import re
from datetime import date, datetime, timedelta, timezone

from . import gemini, langs, readback, scam, schema

IST = timezone(timedelta(hours=5, minutes=30))
MAX_FIELDS = 8
MAX_REASONS = 4

_TEXT = {
    "scam_warning": {
        "ta": "கவனம்! இது மோசடியாகத் தெரிகிறது. பணம் கட்ட வேண்டாம், இதில் உள்ள எண்ணை அழைக்க வேண்டாம். சந்தேகம் இருந்தால் 1930 என்ற எண்ணை அழையுங்கள்.",
        "hi": "सावधान! यह धोखा लगता है। पैसे न भरें, इस पर दिए नंबर पर फ़ोन न करें। शक हो तो 1930 पर फ़ोन करें।",
        "en": "Careful! This looks like a fraud. Do not pay and do not call the number on it. If in doubt, call 1930.",
    },
    "suspicious": {
        "ta": "இதில் சில விஷயங்கள் சந்தேகமாக உள்ளன. அதிகாரப்பூர்வ அலுவலகத்தில் சரிபார்த்த பிறகே செயல்படுங்கள்.",
        "hi": "इसमें कुछ बातें संदिग्ध हैं। आधिकारिक दफ़्तर से जाँच कर के ही कुछ करें।",
        "en": "Some things on this look suspicious. Check with the official office before you act.",
    },
    "deadline": {
        "ta": "கடைசி தேதி {date}. இன்னும் {days} நாட்கள் உள்ளன.",
        "hi": "आख़िरी तारीख़ {date} है। अभी {days} दिन बचे हैं।",
        "en": "The last date is {date}. You have {days} days left.",
    },
    "deadline_today": {"ta": "கடைசி தேதி இன்றுதான்.", "hi": "आख़िरी तारीख़ आज ही है।", "en": "The last date is today."},
    "deadline_past": {
        "ta": "கடைசி தேதி {date} ஏற்கனவே கடந்துவிட்டது. உடனே அலுவலகத்தைத் தொடர்பு கொள்ளுங்கள்.",
        "hi": "आख़िरी तारीख़ {date} निकल चुकी है। तुरंत दफ़्तर से संपर्क करें।",
        "en": "The last date, {date}, has already passed. Contact the office at once.",
    },
    "scam_reply": {
        "ta": "இது மோசடி போலத் தெரிகிறது, அதனால் பதில் எழுத வேண்டாம், பணம் அனுப்ப வேண்டாம். 1930 என்ற எண்ணை அழையுங்கள் அல்லது cybercrime.gov.in இல் புகார் அளியுங்கள்.",
        "hi": "यह धोखा लगता है, इसलिए जवाब न दें और पैसे न भेजें। 1930 पर फ़ोन करें या cybercrime.gov.in पर शिकायत करें।",
        "en": "This looks like a fraud, so do not reply and do not send money. Call 1930 or report it at cybercrime.gov.in.",
    },
}


def _t(key: str, lang_code: str, **kw: object) -> str:
    table = _TEXT[key]
    return table.get(lang_code, table["en"]).format(**kw)


def today() -> date:
    return datetime.now(IST).date()


def _alnum(text: str) -> str:
    return re.sub(r"[^0-9A-Za-z]", "", readback.to_ascii_digits(text)).upper()


MIN_ID_CHARS = 3
MAX_VALUE_CHARS = 200
_GAP = r"[\s/.-]*"  # printed ids and phones are broken up as "04-213 7781" or "98410 12345"


def on_paper(kind: str, value: str, full_text: str) -> bool | None:
    """Is the value printed on the paper, as a whole token? None when we can't tell (dates, names, text).

    '20' must not count as found inside '2026', nor '1500' inside '21500'.
    """
    text = readback.to_ascii_digits(full_text)
    if kind in ("number_id", "phone"):
        chars = _alnum(value)
        if len(chars) < MIN_ID_CHARS:
            return None
        prefix = r"(?:\+?91[\s-]*)?" if kind == "phone" else ""
        body = _GAP.join(re.escape(c) for c in chars)
        return re.search(rf"(?<![0-9A-Za-z]){prefix}{body}(?![0-9A-Za-z])", text, re.IGNORECASE) is not None
    if kind == "amount":
        whole = value.split(".")[0]
        body = ",?".join(re.escape(c) for c in whole)
        return re.search(rf"(?<!\d)(?<!\d,)(?<!\d\.){body}(?:\.\d{{1,2}})?(?![\d,])", text) is not None
    return None


def make_field(raw: dict, lang_code: str, full_text: str | None = None, source: str = "paper") -> dict | None:
    kind = raw.get("kind") if raw.get("kind") in readback.KINDS else "text"
    value_raw = str(raw.get("value") or "").strip()[:MAX_VALUE_CHARS]
    if not value_raw:
        return None
    try:
        value = readback.normalise(kind, value_raw)
    except ValueError:
        kind, value = "text", re.sub(r"\s+", " ", value_raw)
    label_en = str(raw.get("label_en") or "Value").strip()[:80]
    label_local = str(raw.get("label_local") or label_en).strip()[:80]
    return {
        "id": re.sub(r"[^a-z0-9]+", "-", label_en.lower()).strip("-")[:40] or "value",
        "label_en": label_en,
        "label_local": label_local,
        "kind": kind,
        "value": value,
        "display": readback.display(kind, value),
        "readback": readback.prompt(label_local, kind, value, lang_code),
        "on_paper": on_paper(kind, value, full_text) if full_text is not None else None,
        "source": source,
        "status": "unchecked",
    }


def _dedupe_key(field: dict) -> tuple[str, str]:
    """'04-213-7781' and '042137781' are the same consumer number."""
    value = _alnum(field["value"]) if field["kind"] in ("number_id", "phone") else field["value"]
    return field["kind"], value


def _fields(raws: list[dict], lang_code: str, full_text: str | None, source: str) -> list[dict]:
    out: list[dict] = []
    seen_keys: set[tuple[str, str]] = set()
    seen_ids: set[str] = set()
    for raw in raws or []:
        field = make_field(raw, lang_code, full_text, source) if isinstance(raw, dict) else None
        if not field or _dedupe_key(field) in seen_keys:
            continue
        base, unique, n = field["id"], field["id"], 2
        while unique in seen_ids:
            unique, n = f"{base}-{n}", n + 1
        field = {**field, "id": unique}
        seen_keys.add(_dedupe_key(field))
        seen_ids.add(field["id"])
        out.append(field)
        if len(out) == MAX_FIELDS:
            break
    return out


def _deadline(value: str, lang_code: str, now: date) -> tuple[str, int | None, str]:
    """(iso date or '', days left or None, sentence to say)."""
    parsed = readback.parse_date(value or "")
    if not parsed:
        return "", None, ""
    days = (parsed - now).days
    spoken = readback.spell("date", parsed.isoformat(), lang_code)
    if days < 0:
        return parsed.isoformat(), days, _t("deadline_past", lang_code, date=spoken)
    if days == 0:
        return parsed.isoformat(), 0, _t("deadline_today", lang_code)
    return parsed.isoformat(), days, _t("deadline", lang_code, date=spoken, days=days)


def shape_reading(model: dict, lang_code: str, now: date | None = None) -> dict:
    """Turn the model's reading into what the app shows and says. Pure: no network."""
    now = now or today()
    full_text = str(model.get("full_text") or "")[:6000]
    rules = scam.check(full_text)
    level = scam.stricter(scam.level_of(rules), model.get("scam_verdict") or "no_signs")
    # Rule reasons first (checked, localised). The model's own reasons only fill up to MAX_REASONS,
    # so an elder isn't handed nine bullets that say the same thing twice.
    reasons = [{"source": "rule", "id": r.id, "text": scam.reason(r, lang_code)} for r in rules][:MAX_REASONS]
    model_reasons = [{"source": "model", "text": str(t)} for t in (model.get("scam_reasons_local") or []) if str(t).strip()]
    reasons += model_reasons[: max(0, MAX_REASONS - len(reasons))] if len(reasons) < 2 else []
    if level == "no_signs":
        reasons = []

    deadline, days_left, deadline_line = _deadline(str(model.get("deadline") or ""), lang_code, now)
    summary = str(model.get("summary_local") or "").strip()
    consequence = str(model.get("consequence_local") or "").strip()
    spoken = []
    if level == "likely_scam":
        spoken.append(_t("scam_warning", lang_code))
    elif level == "suspicious":
        spoken.append(_t("suspicious", lang_code))
    spoken += [summary, consequence if level != "likely_scam" else "", deadline_line if level != "likely_scam" else ""]

    return {
        "lang": lang_code,
        "is_document": model.get("is_document") is not False,
        "doc_type": model.get("doc_type") if model.get("doc_type") in schema.DOC_TYPES else "other",
        "title_en": str(model.get("title_en") or "")[:200],
        "sender": str(model.get("sender") or "")[:200],
        "summary_local": summary,
        "summary_en": str(model.get("summary_en") or "").strip(),
        "actions": [
            {
                "text_local": str(a.get("text_local", "")),
                "text_en": str(a.get("text_en", "")),
                "by_date": readback.parse_date(str(a.get("by_date", ""))).isoformat()
                if readback.parse_date(str(a.get("by_date", "")))
                else "",
            }
            for a in (model.get("actions") or [])[:6]
            if isinstance(a, dict) and str(a.get("text_local", "")).strip()
        ],
        "deadline": deadline,
        "days_left": days_left,
        "consequence_local": consequence,
        "fields": _fields(model.get("fields") or [], lang_code, full_text, "paper"),
        "scam": {"level": level, "reasons": reasons, "helpline": scam.HELPLINE},
        "official_contact": str(model.get("official_contact") or "")[:200],
        "unclear_local": [str(u) for u in (model.get("unclear_local") or [])[:5] if str(u).strip()],
        "full_text": full_text,
        "speak": " ".join(s for s in spoken if s),
    }


read_cache = gemini.LruCache(32)  # the model's raw reading, keyed by photo hash, language and day


def read_paper(image: bytes, mime: str, lang_code: str) -> dict:
    lang = langs.get(lang_code)
    now = today()
    key = (hashlib.sha256(image).hexdigest(), lang.code, now.isoformat())
    model = read_cache.get(key)
    if model is None:
        model = gemini.generate_json(
            schema.read_system(lang.name, now.isoformat()),
            [gemini.image_part(image, mime), {"text": f"Explain this paper to me in {lang.name}."}],
            schema.READ_SCHEMA,
            temperature=0.1,
        )
        read_cache.put(key, model)
    return shape_reading(model, lang_code, now)


def _letter_with_refs(letter: str, fields: list[dict]) -> tuple[str, list[str]]:
    """Make sure the numbers an office matches a letter on are quoted exactly.

    Enforced: reference/account ids printed on the paper, and any id or amount the person confirmed
    by read-back. Not enforced: other amounts (a reconnection charge), dates and helpline numbers,
    which would only be noise, and ids the model claims but the paper doesn't show.
    Returns (letter, labels we had to add).
    """
    flat = _alnum(letter)

    def required(f: dict) -> bool:
        confirmed = f.get("status") in ("confirmed", "changed")
        if f["kind"] == "number_id":
            return confirmed or f.get("on_paper") is True
        return f["kind"] == "amount" and confirmed

    missing = [f for f in fields if required(f) and _alnum(f["value"].split(".")[0]) not in flat]
    if not missing:
        return letter, []
    block = "\n".join(f"{f['label_en']}: {f['display']}" for f in missing)
    return f"{letter.rstrip()}\n\nReference details:\n{block}\n", [f["label_en"] for f in missing]


def shape_reply(model: dict, fields: list[dict], lang_code: str) -> dict:
    """Pure: check the drafted letter against the confirmed values.

    A letter is offered whenever one was drafted, whatever the model's flag says: the flag
    alone used to hide good letters (a person saying they had paid got no payment letter).
    """
    raw_en = str(model.get("letter_en") or "").strip()
    raw_local = str(model.get("letter_local") or "").strip()
    has_letter = bool(raw_en or raw_local)
    letter_en, added = _letter_with_refs(raw_en, fields) if raw_en else ("", [])
    return {
        "understood_local": str(model.get("understood_local") or "").strip(),
        "intent_en": str(model.get("intent_en") or "").strip(),
        "reply_needed": has_letter,
        "to_en": str(model.get("to_en") or "").strip(),
        "subject_en": str(model.get("subject_en") or "").strip(),
        "letter_en": letter_en,
        "letter_local": raw_local,
        "refs_added": added,
        "new_fields": _fields(model.get("new_fields") or [], lang_code, None, "you"),
        "missing_local": [str(m) for m in (model.get("missing_local") or [])[:4] if str(m).strip()],
        "next_step_local": str(model.get("next_step_local") or "").strip(),
    }


def reply(reading: dict, utterance: str, fields: list[dict], lang_code: str) -> dict:
    if reading.get("scam", {}).get("level") == "likely_scam":
        text = _t("scam_reply", lang_code)
        return {
            "understood_local": "",
            "intent_en": "",
            "reply_needed": False,
            "to_en": "",
            "subject_en": "",
            "letter_en": "",
            "letter_local": "",
            "refs_added": [],
            "new_fields": [],
            "missing_local": [],
            "next_step_local": text,
            "blocked_scam": True,
        }
    lang = langs.get(lang_code)
    context = {
        "paper": {k: reading.get(k) for k in ("doc_type", "title_en", "sender", "summary_en", "deadline", "official_contact")},
        "paper_text": str(reading.get("full_text", ""))[:3000],
        "confirmed_values": [{"label": f["label_en"], "value": f["display"]} for f in fields],
        "person_said": utterance,
    }
    import json

    model = gemini.generate_json(
        schema.reply_system(lang.name, today().isoformat()), [{"text": json.dumps(context, ensure_ascii=False)}], schema.REPLY_SCHEMA
    )
    return shape_reply(model, fields, lang_code)


def correct(field: dict, utterance: str, lang_code: str, use_model: bool = True) -> dict:
    """Apply what the person said to one read-back value."""
    if readback.is_yes(utterance, lang_code):
        return {**field, "status": "confirmed"}
    new_value = ""
    if use_model and gemini.available():
        lang = langs.get(lang_code)
        answer = gemini.generate_json(
            schema.correct_system(lang.name),
            [{"text": f"Field: {field['label_en']} ({field['kind']}). Current value: {field['value']}. Person said: {utterance}"}],
            schema.CORRECT_SCHEMA,
            temperature=0.0,
        )
        if answer.get("confirmed"):
            return {**field, "status": "confirmed"}
        new_value = str(answer.get("value", "")).strip()
    if not new_value:
        new_value = readback.spoken_digits_to_text(utterance) if field["kind"] in ("number_id", "phone", "amount") else utterance.strip()
    updated = make_field({**field, "value": new_value}, lang_code, None, field.get("source", "paper"))
    if updated is None or updated["kind"] != field["kind"]:
        return {**field, "status": "unclear"}
    # The new value came from the person, not the paper, so the old on-paper check no longer applies.
    return {**updated, "id": field["id"], "on_paper": None, "status": "changed"}
