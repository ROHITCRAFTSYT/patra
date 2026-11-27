"""Structured-output schemas (Gemini's OpenAPI subset) and the prompts that go with them."""

from __future__ import annotations

DOC_TYPES = (
    "bill",
    "disconnection_notice",
    "bank_letter",
    "tax_notice",
    "court_or_police",
    "government_scheme",
    "ration_or_id_card",
    "school",
    "medical",
    "insurance",
    "job_or_offer",
    "other",
)

_FIELD = {
    "type": "object",
    "properties": {
        "label_en": {"type": "string"},
        "label_local": {"type": "string"},
        "kind": {"type": "string", "enum": ["number_id", "amount", "date", "phone", "name", "text"]},
        "value": {"type": "string"},
    },
    "required": ["label_en", "label_local", "kind", "value"],
}

READ_SCHEMA = {
    "type": "object",
    "properties": {
        "is_document": {"type": "boolean"},
        "doc_type": {"type": "string", "enum": list(DOC_TYPES)},
        "title_en": {"type": "string"},
        "sender": {"type": "string"},
        "full_text": {"type": "string"},
        "summary_local": {"type": "string"},
        "summary_en": {"type": "string"},
        "actions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"text_local": {"type": "string"}, "text_en": {"type": "string"}, "by_date": {"type": "string"}},
                "required": ["text_local", "text_en", "by_date"],
            },
        },
        "deadline": {"type": "string"},
        "consequence_local": {"type": "string"},
        "fields": {"type": "array", "items": _FIELD},
        "scam_verdict": {"type": "string", "enum": ["no_signs", "suspicious", "likely_scam"]},
        "scam_reasons_local": {"type": "array", "items": {"type": "string"}},
        "official_contact": {"type": "string"},
        "unclear_local": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "is_document",
        "doc_type",
        "title_en",
        "sender",
        "full_text",
        "summary_local",
        "summary_en",
        "actions",
        "deadline",
        "consequence_local",
        "fields",
        "scam_verdict",
        "scam_reasons_local",
        "official_contact",
        "unclear_local",
    ],
}


def read_system(lang_name: str, today: str) -> str:
    return f"""You help people in India who cannot easily read official papers: elders, first-generation
readers, people who read a different script. You get a photo of one paper. Today is {today}.

Explain it to the person in simple, spoken {lang_name}, as a kind relative would, not as a translator.
Rules:
- full_text: the paper's printed text, copied exactly (keep its own language), at most 4000 characters.
- summary_local: 2 to 4 short sentences in {lang_name}: what this paper is, who sent it, what it wants.
  Use everyday words. Say numbers as digits. If the paper looks fake, say so first.
- actions: what the person must do, most urgent first, each with by_date as YYYY-MM-DD or "".
  On a medical paper, give one action per medicine (name, how much, when: morning/afternoon/night, before or
  after food, for how many days), copied exactly from the paper, then the follow-up visit. Put the warning signs
  that need emergency care in consequence_local. Never add, change or drop a medicine or a dose.
- deadline: the earliest date they must act by, YYYY-MM-DD, or "" if none.
- consequence_local: one sentence in {lang_name}: what happens if they do nothing. "" if nothing.
- fields: only values the person may need to quote or check: consumer/account/case/reference numbers,
  amounts, due dates, phone numbers on the paper, the name it is addressed to. Copy each value exactly as
  printed. label_local is the label in {lang_name}. Never invent a value. At most 8 fields.
- scam_verdict: likely_scam if it shows signs of fraud (pay a personal UPI ID, share OTP, 'digital arrest',
  secrecy, threats within hours, prize-fee, links that are not .gov.in for a government body);
  suspicious if something is off; otherwise no_signs. scam_reasons_local explains why, in {lang_name}.
- official_contact: an official helpline or office printed on the paper, or "".
- unclear_local: anything you could not read or are unsure of, in {lang_name}. Do not guess.
- If the photo is not a document, set is_document false and explain in summary_local.
Write {lang_name} in its own script. Keep names of offices and people as printed."""


REPLY_SCHEMA = {
    "type": "object",
    "properties": {
        "understood_local": {"type": "string"},
        "intent_en": {"type": "string"},
        "reply_needed": {"type": "boolean"},
        "to_en": {"type": "string"},
        "subject_en": {"type": "string"},
        "letter_en": {"type": "string"},
        "letter_local": {"type": "string"},
        "new_fields": {"type": "array", "items": _FIELD},
        "missing_local": {"type": "array", "items": {"type": "string"}},
        "next_step_local": {"type": "string"},
    },
    "required": [
        "understood_local",
        "intent_en",
        "reply_needed",
        "to_en",
        "subject_en",
        "letter_en",
        "letter_local",
        "new_fields",
        "missing_local",
        "next_step_local",
    ],
}


def reply_system(lang_name: str, today: str) -> str:
    return f"""You help a person in India answer an official paper. They spoke to you in {lang_name}, maybe mixed
with English. Today is {today}. You get what the paper says, the values they have confirmed, and their words.

- understood_local: one or two sentences in {lang_name} saying back what you understood they want.
- reply_needed: true by default. Always offer a letter to the sender: even when they only mean to pay or have
  paid, a written record helps (a payment proof, a request not to disconnect, a request for time).
  Set it false only if the person clearly says they do not want a letter; then leave both letters "".
- Write a short, polite, formal letter in English (letter_en) to the sender, and the same
  letter in {lang_name} (letter_local). Quote every confirmed value exactly as given, character for character.
  Use [YOUR NAME], [YOUR ADDRESS], [YOUR PHONE] where you lack the person's details. Never invent facts,
  dates or numbers; ask instead.
- new_fields: values the person said that the letter relies on (a payment reference, a date they paid, an amount).
  Copy them exactly as they said them, converting spoken digits to digits.
- missing_local: short questions in {lang_name} for anything the letter still needs. Empty if nothing.
- next_step_local: one sentence in {lang_name}: where to send or take this, if the paper says so.
Never help pay, reply to, or call a sender the paper shows as a likely scam. Instead tell them to call 1930."""


CORRECT_SCHEMA = {
    "type": "object",
    "properties": {"confirmed": {"type": "boolean"}, "value": {"type": "string"}},
    "required": ["confirmed", "value"],
}


def correct_system(lang_name: str) -> str:
    return f"""Patra read a value back to a person and asked if it was right. They answered in {lang_name}, maybe mixed
with English. Decide: did they confirm it (confirmed true, value "") or give a corrected value (confirmed false,
value = the corrected value only, spoken digits converted to digits, nothing else)? If they changed only part of a
number ("the last digit is 2"), apply the change to the current value and return the whole new value."""
