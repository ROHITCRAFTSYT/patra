"""Scam signals that do not depend on a model.

The model also judges whether a paper is genuine, but a model can be talked round by an
official-looking letterhead. These rules are a floor: if a rule fires, Patra never shows a
paper as safer than the rule says, whatever the model thought.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from urllib.parse import urlsplit

LEVELS = ("no_signs", "suspicious", "likely_scam")
HELPLINE = "1930"  # National Cyber Crime Helpline (cybercrime.gov.in)


# Genuine bank and utility papers carry warnings like "Never share your OTP with anyone".
# A rule marked `negatable` ignores a match that such a warning word comes just before.
_NEGATION = re.compile(r"\b(never|do\s+not|don't|dont|not\s+to|will\s+not|won't|beware|no\s+one|nobody)\b", re.IGNORECASE)
_LOOKBACK = 40
_LOOKAHEAD = 30


@dataclass(frozen=True)
class Rule:
    id: str
    level: str
    test: Callable[[str], bool]
    en: str
    ta: str
    hi: str


def _matcher(pattern: str, negatable: bool, unless: str | None) -> Callable[[str], bool]:
    compiled = re.compile(pattern, re.IGNORECASE)
    exclude = re.compile(unless, re.IGNORECASE) if unless else None

    def test(text: str) -> bool:
        for m in compiled.finditer(text):
            if negatable and _NEGATION.search(text[max(0, m.start() - _LOOKBACK) : m.end()]):
                continue
            if exclude and exclude.search(text[m.start() : m.end() + _LOOKAHEAD]):
                continue
            return True
        return False

    return test


def _r(id: str, level: str, pattern: str, en: str, ta: str, hi: str, *, negatable: bool = False, unless: str | None = None) -> Rule:
    return Rule(id, level, _matcher(pattern, negatable, unless), en, ta, hi)


_SHORTENERS = re.compile(r"\b(bit\.ly|tinyurl\.com|t\.me|wa\.me|cutt\.ly|is\.gd|rb\.gy)/", re.IGNORECASE)
_URL = re.compile(r"(?:https?://|\bwww\.)[^\s<>\"')]+", re.IGNORECASE)
_BAIT_WORDS = frozenset({"kyc", "aadhaar", "aadhar", "pan", "refund", "electricity", "eb", "bill", "update", "verify", "reward"})
_OFFICIAL_SUFFIXES = (".gov.in", ".nic.in")


def _host(url: str) -> str:
    url = url if "://" in url else "http://" + url
    try:
        return (urlsplit(url).hostname or "").lower().rstrip(".")
    except ValueError:
        return ""


def _is_official(host: str) -> bool:
    return host in ("gov.in", "nic.in") or host.endswith(_OFFICIAL_SUFFIXES)


def _odd_link(text: str) -> bool:
    """A short link, or a non-government link whose host is built from bait words (eb-bill-update.in)."""
    if _SHORTENERS.search(text):
        return True
    for url in _URL.findall(text):
        host = _host(url)
        if host and not _is_official(host) and _BAIT_WORDS & set(re.split(r"[.-]", host)):
            return True
    return False


RULES: tuple[Rule, ...] = (
    _r(
        "digital_arrest",
        "likely_scam",
        r"digital(ly)?\s*arrest|arrest\s+warrant.{0,80}(video\s*call|skype|whatsapp)|(video\s*call|skype|whatsapp).{0,80}arrest",
        "It talks about a 'digital arrest' or an arrest over video call. Police in India do not arrest anyone over a video call.",
        "'டிஜிட்டல் கைது' அல்லது வீடியோ அழைப்பில் கைது என்று சொல்கிறது. இந்தியாவில் காவல்துறை வீடியோ அழைப்பில் யாரையும் கைது செய்வதில்லை.",
        "इसमें 'डिजिटल अरेस्ट' या वीडियो कॉल पर गिरफ़्तारी की बात है। भारत में पुलिस वीडियो कॉल पर किसी को गिरफ़्तार नहीं करती।",
    ),
    _r(
        "share_otp",
        "likely_scam",
        r"(share|tell|send|provide|give).{0,30}\b(otp|one[\s-]*time\s*password|pin(?!\s*code)|cvv)\b|\b(otp|cvv)\b.{0,30}\b(share|tell|send)\b",
        "It asks for an OTP, PIN or CVV. No bank or government office will ever ask for these.",
        "OTP, PIN அல்லது CVV கேட்கிறது. எந்த வங்கியும் அரசு அலுவலகமும் இவற்றை ஒருபோதும் கேட்காது.",
        "यह OTP, PIN या CVV माँगता है। कोई बैंक या सरकारी दफ़्तर इन्हें कभी नहीं माँगता।",
        negatable=True,
    ),
    _r(
        "pay_to_personal_upi",
        "likely_scam",
        r"\b[\w.\-]{2,}@(ok(sbi|axis|icici|hdfcbank)|ybl|paytm|ibl|axl|upi|apl|fam|jupiteraxis|slc)\b(?!\.\w)",
        "It asks you to pay a personal UPI ID. Government fines and dues are not paid to a person's UPI ID.",
        "ஒருவரின் தனிப்பட்ட UPI ID-க்கு பணம் அனுப்பச் சொல்கிறது. அரசு அபராதமும் கட்டணமும் தனி நபரின் UPI-க்கு கட்டப்படுவதில்லை.",
        "यह किसी व्यक्ति की UPI ID पर पैसे भेजने को कहता है। सरकारी जुर्माना या बकाया किसी व्यक्ति की UPI ID पर नहीं भरा जाता।",
    ),
    _r(
        "agency_pay_now",
        "likely_scam",
        r"\b(cbi|enforcement\s+directorate|narcotics|ncb|supreme\s+court|cyber\s*(crime)?\s*(cell|police))\b.{0,200}\b(pay|deposit|transfer|security\s+amount|verification\s+fee)\b",
        "It claims to be from a police, court or central agency and asks you to pay. These agencies do not collect money like this.",
        "காவல்துறை, நீதிமன்றம் அல்லது மத்திய அமைப்பு என்று சொல்லி பணம் கேட்கிறது. இந்த அமைப்புகள் இப்படி பணம் வசூலிப்பதில்லை.",
        "यह पुलिस, अदालत या केंद्रीय एजेंसी होने का दावा करके पैसे माँगता है। ये एजेंसियाँ इस तरह पैसे नहीं लेतीं।",
    ),
    _r(
        "secrecy",
        "likely_scam",
        r"(do\s+not|don't|must\s+not)\s+(tell|inform|share\s+this\s+with|discuss).{0,40}(anyone|family|relatives|bank|police)|keep\s+this\s+(strictly\s+)?confidential",
        "It tells you not to tell your family or the bank. Real notices never ask you to keep them secret.",
        "குடும்பத்திடமோ வங்கியிடமோ சொல்லக் கூடாது என்கிறது. உண்மையான அறிவிப்புகள் ரகசியமாக வைக்கச் சொல்வதில்லை.",
        "यह कहता है कि परिवार या बैंक को न बताएँ। असली नोटिस कभी गुप्त रखने को नहीं कहते।",
        unless=r"\b(otp|pin|cvv|password)\b",
    ),
    _r(
        "gift_or_lottery",
        "likely_scam",
        r"(you\s+have\s+won|lottery|lucky\s+draw|prize\s+money|kbc).{0,120}(fee|tax|charges|pay|deposit)",
        "It says you have won a prize but must pay a fee first. That is a classic scam.",
        "நீங்கள் பரிசு வென்றீர்கள், ஆனால் முதலில் கட்டணம் செலுத்த வேண்டும் என்கிறது. இது பழைய மோசடி.",
        "यह कहता है कि आपने इनाम जीता है पर पहले फ़ीस भरनी होगी। यह पुराना धोखा है।",
    ),
    _r(
        "short_deadline_threat",
        "suspicious",
        r"(pay|deposit|transfer|blocked|suspended|deactivated|disconnected|arrest|legal\s+action|penalty|cancelled).{0,80}within\s+\d{1,2}\s*(hours?|hrs?|minutes?|mins?)\b|within\s+\d{1,2}\s*(hours?|hrs?|minutes?|mins?)\b.{0,80}(pay|deposit|transfer|blocked|suspended|deactivated|disconnected|arrest|legal\s+action|penalty|cancelled)|(account|sim|number|aadhaar|pan|connection).{0,40}(blocked|suspended|deactivated|disconnected).{0,40}(today|tonight|immediately|within)",
        "It threatens to block or cut something within hours. Real notices give you days and a written reason.",
        "சில மணி நேரத்தில் தடை அல்லது துண்டிப்பு என்று மிரட்டுகிறது. உண்மையான அறிவிப்புகள் நாட்கள் அவகாசமும் காரணமும் தரும்.",
        "यह कुछ घंटों में बंद करने की धमकी देता है। असली नोटिस कुछ दिन का समय और लिखित कारण देते हैं।",
    ),
    Rule(
        "shortened_or_odd_link",
        "suspicious",
        _odd_link,
        "It has a short link or a link that is not a government (.gov.in) site. Do not open it.",
        "சுருக்கப்பட்ட இணைப்பு அல்லது அரசு (.gov.in) அல்லாத இணைப்பு உள்ளது. அதைத் திறக்க வேண்டாம்.",
        "इसमें छोटा लिंक या ऐसा लिंक है जो सरकारी (.gov.in) साइट नहीं है। उसे न खोलें।",
    ),
    _r(
        "call_personal_mobile",
        "suspicious",
        r"(call|contact|whatsapp).{0,40}(officer|executive|sir|madam|inspector).{0,40}\b[6-9]\d{9}\b|\b[6-9]\d{9}\b.{0,40}(officer|executive|inspector)",
        "It asks you to call an 'officer' on a personal mobile number. Check the number on the official website instead.",
        "ஒரு 'அதிகாரியை' தனிப்பட்ட மொபைல் எண்ணில் அழைக்கச் சொல்கிறது. அதிகாரப்பூர்வ இணையதளத்தில் உள்ள எண்ணைச் சரிபாருங்கள்.",
        "यह किसी 'अधिकारी' को निजी मोबाइल नंबर पर फ़ोन करने को कहता है। आधिकारिक वेबसाइट पर दिया नंबर देखें।",
    ),
)


def check(text: str) -> list[Rule]:
    """Rules that fire on the text, most serious first. Line breaks from OCR are flattened first."""
    flat = " ".join((text or "").split())
    hits = [rule for rule in RULES if rule.test(flat)]
    return sorted(hits, key=lambda r: -LEVELS.index(r.level))


def level_of(rules: list[Rule]) -> str:
    return max((r.level for r in rules), key=LEVELS.index, default="no_signs")


def stricter(a: str, b: str) -> str:
    a = a if a in LEVELS else "suspicious"
    b = b if b in LEVELS else "suspicious"
    return a if LEVELS.index(a) >= LEVELS.index(b) else b


def reason(rule: Rule, lang_code: str) -> str:
    return {"ta": rule.ta, "hi": rule.hi}.get(lang_code, rule.en)
