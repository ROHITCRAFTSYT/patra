from datetime import date

from patra import pipeline, schema

EB_TEXT = (
    "KAVERI POWER DISTRIBUTION LTD (SAMPLE). Disconnection notice. Consumer No: 04-213-7781. Name: S. Lakshmi. "
    "Arrears: Rs. 1,240.00. Pay on or before 05/12/2026 at the section office or https://kpdl.tn.gov.in/pay. "
    "Helpline 1912."
)

EB_MODEL = {
    "is_document": True,
    "doc_type": "disconnection_notice",
    "title_en": "Electricity disconnection notice",
    "sender": "Kaveri Power Distribution Ltd",
    "full_text": EB_TEXT,
    "summary_local": "இது மின் இணைப்பு துண்டிப்பு அறிவிப்பு.",
    "summary_en": "Disconnection notice for unpaid arrears.",
    "actions": [{"text_local": "ரூ.1,240 கட்டுங்கள்", "text_en": "Pay Rs 1,240", "by_date": "2026-12-05"}],
    "deadline": "2026-12-05",
    "consequence_local": "கட்டாவிட்டால் மின் இணைப்பு துண்டிக்கப்படும்.",
    "fields": [
        {"label_en": "Consumer number", "label_local": "நுகர்வோர் எண்", "kind": "number_id", "value": "04-213-7781"},
        {"label_en": "Amount due", "label_local": "கட்ட வேண்டிய தொகை", "kind": "amount", "value": "Rs. 1,240.00"},
        {"label_en": "Due date", "label_local": "கடைசி தேதி", "kind": "date", "value": "05/12/2026"},
        {"label_en": "Made-up number", "label_local": "எண்", "kind": "number_id", "value": "99999"},
        {"label_en": "Consumer number", "label_local": "நுகர்வோர் எண்", "kind": "number_id", "value": "042137781"},
        {"label_en": "Empty", "label_local": "", "kind": "text", "value": "  "},
    ],
    "scam_verdict": "no_signs",
    "scam_reasons_local": [],
    "official_contact": "1912",
    "unclear_local": [],
}

NOW = date(2026, 11, 27)


def test_reading_normalises_fields_and_flags_values_not_on_the_paper():
    out = pipeline.shape_reading(EB_MODEL, "ta", NOW)
    values = {f["label_en"]: f for f in out["fields"]}
    assert values["Consumer number"]["value"] == "04-213-7781"
    assert values["Consumer number"]["on_paper"] is True
    assert values["Amount due"]["value"] == "1240"
    assert values["Amount due"]["display"] == "₹1,240"
    assert values["Due date"]["value"] == "2026-12-05"
    assert values["Made-up number"]["on_paper"] is False
    assert len(out["fields"]) == 4  # the duplicate consumer number and the empty value are dropped


def test_reading_deadline_and_spoken_text():
    out = pipeline.shape_reading(EB_MODEL, "ta", NOW)
    assert out["deadline"] == "2026-12-05"
    assert out["days_left"] == 8
    assert out["speak"].startswith("இது மின் இணைப்பு")
    assert "8 நாட்கள்" in out["speak"]
    assert out["scam"]["level"] == "no_signs"


def test_rules_override_a_model_that_says_no_signs():
    fake = {**EB_MODEL, "full_text": "You are under digital arrest. Pay Rs 49,000 to verify.cbi@okaxis now.", "scam_verdict": "no_signs"}
    out = pipeline.shape_reading(fake, "en", NOW)
    assert out["scam"]["level"] == "likely_scam"
    assert out["speak"].startswith("Careful!")
    assert "days left" not in out["speak"]  # no deadline pressure on a scam
    assert any(r["source"] == "rule" for r in out["scam"]["reasons"])


def test_model_suspicion_is_kept_when_rules_are_silent():
    out = pipeline.shape_reading({**EB_MODEL, "scam_verdict": "suspicious", "scam_reasons_local": ["Logo looks wrong"]}, "en", NOW)
    assert out["scam"]["level"] == "suspicious"
    assert out["scam"]["reasons"] == [{"source": "model", "text": "Logo looks wrong"}]


def test_past_deadline():
    out = pipeline.shape_reading({**EB_MODEL, "deadline": "2026-11-20"}, "en", NOW)
    assert out["days_left"] == -7
    assert "already passed" in out["speak"]


def test_bad_doc_type_and_bad_dates_are_cleaned():
    out = pipeline.shape_reading(
        {**EB_MODEL, "doc_type": "spaceship", "deadline": "soon", "actions": [{"text_local": "x", "text_en": "x", "by_date": "tomorrow"}]},
        "en",
        NOW,
    )
    assert out["doc_type"] == "other"
    assert out["deadline"] == "" and out["days_left"] is None
    assert out["actions"][0]["by_date"] == ""


def _fields():
    return pipeline.shape_reading(EB_MODEL, "en", NOW)["fields"][:2]


def test_reply_adds_confirmed_values_the_letter_forgot():
    model = {
        "understood_local": "You already paid.",
        "intent_en": "dispute",
        "reply_needed": True,
        "to_en": "AE",
        "subject_en": "Paid",
        "letter_en": "Dear Sir, I paid my bill for consumer number 04 213 7781 on 20 November.",
        "letter_local": "...",
        "new_fields": [{"label_en": "Payment reference", "label_local": "Ref", "kind": "number_id", "value": "UTR 4471 2290"}],
        "missing_local": [],
        "next_step_local": "",
    }
    fields = pipeline.shape_reading(EB_MODEL, "en", NOW)["fields"]
    fields = [{**f, "status": "confirmed"} if f["label_en"] == "Amount due" else f for f in fields]
    out = pipeline.shape_reply(model, fields, "en")
    assert out["refs_added"] == [
        "Amount due"
    ]  # ids and amounts only: no due date or helpline noise  # the consumer number was there, spaced differently
    assert "Amount due: ₹1,240" in out["letter_en"]
    assert out["new_fields"][0]["value"] == "UTR44712290"
    assert out["new_fields"][0]["source"] == "you"


def test_no_letter_when_model_wrote_none():
    out = pipeline.shape_reply({"reply_needed": False, "letter_en": "", "letter_local": "  "}, _fields(), "en")
    assert out["reply_needed"] is False
    assert out["letter_en"] == "" and out["letter_local"] == "" and out["refs_added"] == []


def test_a_drafted_letter_is_offered_even_if_the_flag_says_no():
    model = {"reply_needed": False, "letter_en": "Dear Sir, I have paid my bill.", "letter_local": "ஐயா, கட்டிவிட்டேன்."}
    fields = [{**f, "status": "confirmed"} for f in _fields()]
    out = pipeline.shape_reply(model, fields, "en")
    assert out["reply_needed"] is True
    assert out["letter_local"] == "ஐயா, கட்டிவிட்டேன்."
    assert out["refs_added"]  # confirmed values are still enforced on the offered letter


def test_reply_prompt_offers_a_letter_by_default():
    prompt = schema.reply_system("Tamil", "2026-11-27")
    assert "reply_needed: true by default" in prompt
    assert "just paying" not in prompt


def test_reply_to_a_scam_never_calls_the_model(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("model must not be called")

    monkeypatch.setattr(pipeline.gemini, "generate_json", boom)
    out = pipeline.reply({"scam": {"level": "likely_scam"}}, "I will pay", [], "ta")
    assert out["blocked_scam"] is True
    assert "1930" in out["next_step_local"]


def test_correct_yes_without_model(monkeypatch):
    monkeypatch.setattr(pipeline.gemini, "generate_json", lambda *a, **k: (_ for _ in ()).throw(AssertionError()))
    field = _fields()[0]
    assert pipeline.correct(field, "சரி", "ta")["status"] == "confirmed"


def test_correct_with_spoken_digits_offline():
    field = _fields()[0]
    out = pipeline.correct(field, "zero four two one three seven seven eight two", "en", use_model=False)
    assert out["status"] == "changed"
    assert out["value"] == "042137782"
    assert out["id"] == field["id"]
    assert "two" in out["readback"]


def test_correct_uses_model_answer(monkeypatch):
    monkeypatch.setattr(pipeline.gemini, "available", lambda: True)
    monkeypatch.setattr(pipeline.gemini, "generate_json", lambda *a, **k: {"confirmed": False, "value": "042137782"})
    out = pipeline.correct(_fields()[0], "last digit is two", "en")
    assert out["value"] == "042137782" and out["status"] == "changed"


def test_correct_unclear_when_value_is_not_the_right_kind(monkeypatch):
    monkeypatch.setattr(pipeline.gemini, "available", lambda: True)
    monkeypatch.setattr(pipeline.gemini, "generate_json", lambda *a, **k: {"confirmed": False, "value": "no idea"})
    amount = _fields()[1]
    assert pipeline.correct(amount, "I don't know", "en")["status"] == "unclear"


def test_scam_reasons_are_capped_and_rules_come_first():
    text = "DIGITAL ARREST. Pay to a.b@okaxis within 2 hours. Do not tell your family. http://x-kyc-check.in Call officer 9000000001"
    out = pipeline.shape_reading({**EB_MODEL, "full_text": text, "scam_reasons_local": ["m1", "m2", "m3"]}, "en", NOW)
    assert len(out["scam"]["reasons"]) == pipeline.MAX_REASONS
    assert all(r["source"] == "rule" for r in out["scam"]["reasons"])


def test_unconfirmed_amounts_and_unverified_ids_are_not_forced_into_the_letter():
    fields = pipeline.shape_reading(EB_MODEL, "en", NOW)["fields"]  # all unchecked; "Made-up number" not on paper
    out = pipeline.shape_reply({"reply_needed": True, "letter_en": "I paid for consumer 042137781."}, fields, "en")
    assert out["refs_added"] == []


def test_on_paper_matches_whole_tokens_only():
    paper = "Bill date 20-11-2026. Arrears Rs 21,500. Consumer No. 04-213-7781. Call +91 90000 00001."
    assert pipeline.on_paper("amount", "1500", paper) is False
    assert pipeline.on_paper("amount", "21500", paper) is True
    assert pipeline.on_paper("number_id", "042137781", paper) is True
    assert pipeline.on_paper("number_id", "2137", paper) is False
    assert pipeline.on_paper("phone", "9000000001", paper) is True
    assert pipeline.on_paper("number_id", "04", paper) is None


def test_reading_survives_null_model_values():
    out = pipeline.shape_reading({"fields": None, "actions": None, "summary_local": None, "scam_verdict": None}, "en", date(2026, 11, 27))
    assert out["fields"] == [] and out["actions"] == [] and out["summary_local"] == ""


def test_same_photo_is_read_by_the_model_once(monkeypatch):
    calls = []
    monkeypatch.setattr(pipeline, "read_cache", pipeline.gemini.LruCache(4))
    monkeypatch.setattr(pipeline.gemini, "generate_json", lambda *a, **k: calls.append(1) or {"summary_local": "ok", "fields": []})
    first = pipeline.read_paper(b"same-photo", "image/png", "en")
    second = pipeline.read_paper(b"same-photo", "image/png", "en")
    pipeline.read_paper(b"same-photo", "image/png", "ta")
    assert first == second and len(calls) == 2
