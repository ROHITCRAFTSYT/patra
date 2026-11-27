"""Languages Patra speaks, and the words it needs to read values back exactly.

`tested` marks the languages we have tried with real speakers. The others work through the
model but are labelled as untested in the app, so we never claim more than we have checked.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Lang:
    code: str
    name: str  # English name, used in prompts
    native: str  # shown on the language chip
    bcp47: str  # for the browser's speech recogniser
    tested: bool
    digits: tuple[str, ...] | None  # spoken words for 0-9, or None to say the digit itself
    months: tuple[str, ...] | None  # month names, January first
    is_it_right: str
    yes_words: tuple[str, ...]


LANGS: dict[str, Lang] = {
    "ta": Lang(
        "ta",
        "Tamil",
        "தமிழ்",
        "ta-IN",
        True,
        ("பூஜ்ஜியம்", "ஒன்று", "இரண்டு", "மூன்று", "நான்கு", "ஐந்து", "ஆறு", "ஏழு", "எட்டு", "ஒன்பது"),
        ("ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"),
        "சரியா?",
        ("சரி", "ஆமா", "ஆமாம்", "correct", "yes", "ok", "okay", "சரிதான்"),
    ),
    "hi": Lang(
        "hi",
        "Hindi",
        "हिन्दी",
        "hi-IN",
        True,
        ("शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ"),
        ("जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"),
        "सही है?",
        ("हाँ", "हां", "सही", "सही है", "जी", "जी हाँ", "ठीक", "ठीक है", "yes", "correct", "ok", "okay", "haan"),
    ),
    "en": Lang(
        "en",
        "English",
        "English",
        "en-IN",
        True,
        ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"),
        ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"),
        "Is that right?",
        ("yes", "yeah", "correct", "right", "ok", "okay", "that's right", "yes it is"),
    ),
    "te": Lang("te", "Telugu", "తెలుగు", "te-IN", False, None, None, "సరైనదేనా?", ("అవును", "సరే", "yes", "ok")),
    "kn": Lang("kn", "Kannada", "ಕನ್ನಡ", "kn-IN", False, None, None, "ಸರಿಯೇ?", ("ಹೌದು", "ಸರಿ", "yes", "ok")),
    "ml": Lang("ml", "Malayalam", "മലയാളം", "ml-IN", False, None, None, "ശരിയാണോ?", ("അതെ", "ശരി", "yes", "ok")),
    "bn": Lang("bn", "Bengali", "বাংলা", "bn-IN", False, None, None, "ঠিক আছে?", ("হ্যাঁ", "ঠিক", "yes", "ok")),
    "mr": Lang("mr", "Marathi", "मराठी", "mr-IN", False, None, None, "बरोबर आहे?", ("हो", "बरोबर", "yes", "ok")),
}

CODES = tuple(LANGS)
CODE_PATTERN = "^(" + "|".join(CODES) + ")$"


def get(code: str) -> Lang:
    return LANGS.get(code, LANGS["en"])


def public() -> list[dict]:
    return [{"code": x.code, "name": x.name, "native": x.native, "bcp47": x.bcp47, "tested": x.tested} for x in LANGS.values()]
