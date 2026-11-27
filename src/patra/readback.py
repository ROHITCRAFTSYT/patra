"""Read critical values back exactly, the way an air-traffic controller would.

Speech recognition in Indian languages is weakest on exactly the things that matter on a
government paper: account numbers, amounts and dates. So Patra never lets a model paraphrase
these. Each value is normalised here, in code, and spoken back digit by digit before anything
is sent. The person confirms it or corrects it by voice.
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal

from . import langs

KINDS = ("number_id", "amount", "date", "phone", "name", "text")

_SCALES = {
    "lakh": Decimal(100_000),
    "lakhs": Decimal(100_000),
    "lac": Decimal(100_000),
    "लाख": Decimal(100_000),
    "லட்சம்": Decimal(100_000),
    "crore": Decimal(10_000_000),
    "crores": Decimal(10_000_000),
    "करोड़": Decimal(10_000_000),
    "கோடி": Decimal(10_000_000),
}
_SCALE = re.compile(r"^\s*(" + "|".join(sorted(_SCALES, key=len, reverse=True)) + r")(?![A-Za-z])", re.IGNORECASE)
_POINT_WORDS = ("point", "புள்ளி", "दशमलव", "पॉइंट")

_DIGIT_WORDS = {
    # Spoken digits a person might say when correcting a value (all lower-case).
    **{w: str(i) for i, w in enumerate(langs.LANGS["en"].digits or ())},
    **{w: str(i) for i, w in enumerate(langs.LANGS["ta"].digits or ())},
    **{w: str(i) for i, w in enumerate(langs.LANGS["hi"].digits or ())},
    "oh": "0",
    "o": "0",
    "nil": "0",
    "சுழியம்": "0",
    "பூஜ்யம்": "0",
    "ஜீரோ": "0",
    "पांच": "5",
    "छः": "6",
}
_DEVANAGARI = str.maketrans("०१२३४५६७८९", "0123456789")
_TAMIL_DIGITS = str.maketrans("௦௧௨௩௪௫௬௭௮௯", "0123456789")


def to_ascii_digits(text: str) -> str:
    return text.translate(_DEVANAGARI).translate(_TAMIL_DIGITS)


def spoken_digits_to_text(text: str) -> str:
    """'zero four two' or 'ஒன்று இரண்டு' -> '042' / '12'; other words are kept."""
    out: list[str] = []
    repeat = 1
    for token in re.split(r"[\s,.-]+", to_ascii_digits(text.strip())):
        if not token:
            continue
        low = token.lower()
        if low in ("double", "டபுள்", "डबल"):
            repeat = 2
            continue
        if low in ("triple", "ட்ரிபிள்", "ट्रिपल"):
            repeat = 3
            continue
        if low in _POINT_WORDS:
            out.append(".")
            repeat = 1
            continue
        digit = _DIGIT_WORDS.get(low)
        out.extend([digit if digit is not None else token] * (repeat if digit is not None else 1))
        repeat = 1
    return re.sub(r"(?<=[\d.]) (?=[\d.])", "", " ".join(out))


def normalise(kind: str, value: str) -> str:
    """Canonical form of a value. Raises ValueError if it can't be one of `kind`."""
    raw = to_ascii_digits(str(value or "").strip())
    if kind == "number_id":
        # Keep the printed separators (INV-2026-27/0045) so a letter quotes what the paper shows.
        cleaned = re.sub(r"[^0-9A-Za-z/-]", "", raw).upper()
        cleaned = re.sub(r"([/-])[/-]+", r"\1", cleaned).strip("/-")
        if not cleaned:
            raise ValueError("empty id")
        return cleaned
    if kind == "phone":
        digits = re.sub(r"\D", "", raw)
        if digits.startswith("91") and len(digits) == 12:
            digits = digits[2:]
        if len(digits) < 3:
            raise ValueError("not a phone number")
        return digits
    if kind == "amount":
        match = re.search(r"\d[\d,]*(?:\.\d{1,2})?", raw)
        if not match:
            raise ValueError("no amount")
        number = Decimal(match.group(0).replace(",", ""))
        scale = _SCALE.search(raw[match.end() :])
        if scale:
            number *= _SCALES[scale.group(1).lower()]
        text = f"{number.quantize(Decimal('0.01')):f}"
        return text[:-3] if text.endswith(".00") else text
    if kind == "date":
        parsed = parse_date(raw)
        if parsed is None:
            raise ValueError("not a date")
        return parsed.isoformat()
    cleaned = re.sub(r"\s+", " ", raw)
    if not cleaned:
        raise ValueError("empty")
    return cleaned


_EN_MONTHS = tuple(m.lower() for m in langs.LANGS["en"].months or ())
_LOCAL_MONTHS = {m.lower(): i for code in ("ta", "hi") for i, m in enumerate(langs.LANGS[code].months or (), 1)}
_MIN_MONTH_PREFIX = 3


def _month(word: str) -> int | None:
    """'Nov', 'Sept', 'November' or a Tamil/Hindi month name. 'Marketing' is not March."""
    word = word.lower().strip(".,")
    if word in _LOCAL_MONTHS:
        return _LOCAL_MONTHS[word]
    if len(word) < _MIN_MONTH_PREFIX:
        return None
    for i, name in enumerate(_EN_MONTHS, 1):
        if name.startswith(word):
            return i
    return None


def _year(token: str) -> int | None:
    if not token.isdigit() or len(token) not in (2, 4):
        return None
    return 2000 + int(token) if len(token) == 2 else int(token)


def _safe_date(y: int | None, m: int | None, d: int) -> date | None:
    if y is None or m is None:
        return None
    try:
        return date(y, m, d)
    except ValueError:
        return None


def parse_date(text: str) -> date | None:
    """ISO, d/m/y (2- or 4-digit year), and month-name forms: '20 Nov 2026', '20-Nov-26', 'November 20, 2026'."""
    text = to_ascii_digits(text.strip())
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
    if m:
        return _safe_date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{2}|\d{4})", text)
    if m:
        return _safe_date(_year(m.group(3)), int(m.group(2)), int(m.group(1)))
    words = [w for w in re.split(r"[\s,/.-]+", text) if w]
    if len(words) == 3:
        for d_i, m_i in ((0, 1), (1, 0)):
            day = re.sub(r"(st|nd|rd|th)$", "", words[d_i].lower())
            month = _month(words[m_i])
            if month and day.isdigit():
                return _safe_date(_year(words[2]), month, int(day))
    return None


def indian_grouping(number: str) -> str:
    """'124000' -> '1,24,000' (lakh grouping), keeping any paise."""
    whole, _, paise = number.partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        whole = ",".join(groups) + "," + tail
    return whole + ("." + paise if paise else "")


def spell(kind: str, value: str, lang_code: str) -> str:
    """How the value is said aloud. Ids and phone numbers digit by digit, in groups."""
    lang = langs.get(lang_code)
    if kind in ("number_id", "phone"):
        groups = _id_groups(value) if kind == "number_id" else _phone_groups(value)
        words = []
        for group in groups:
            words.append(" ".join(_say_char(ch, lang) for ch in group))
        return ", ".join(words)
    if kind == "amount":
        return {"ta": "ரூபாய்", "hi": "रुपये"}.get(lang.code, "rupees") + " " + indian_grouping(value)
    if kind == "date":
        parsed = parse_date(value)
        if parsed and lang.months:
            return f"{parsed.day} {lang.months[parsed.month - 1]} {parsed.year}"
        return value
    return value


def _id_groups(value: str) -> list[str]:
    """Each printed segment of an id ('04-213-7781'), long segments split into threes."""
    groups: list[str] = []
    for segment in re.split(r"[/-]", value):
        groups.extend(segment[i : i + 3] for i in range(0, len(segment), 3))
    return [g for g in groups if g]


def _phone_groups(digits: str) -> list[str]:
    if len(digits) == 10:
        return [digits[:5], digits[5:]]
    return [digits[i : i + 4] for i in range(0, len(digits), 4)]


def _say_char(ch: str, lang: langs.Lang) -> str:
    if ch.isdigit() and lang.digits:
        return lang.digits[int(ch)]
    return ch


def display(kind: str, value: str) -> str:
    """How the value is shown on screen."""
    if kind == "amount":
        return "₹" + indian_grouping(value)
    if kind == "date":
        parsed = parse_date(value)
        return parsed.strftime("%d %b %Y") if parsed else value
    if kind == "phone" and len(value) == 10:
        return value[:5] + " " + value[5:]
    return value


def prompt(label_local: str, kind: str, value: str, lang_code: str) -> str:
    """The full sentence Patra says for one field: label, value, and 'is that right?'."""
    return f"{label_local}: {spell(kind, value, lang_code)}. {langs.get(lang_code).is_it_right}"


def is_yes(utterance: str, lang_code: str) -> bool:
    # Strip punctuation only: \w does not match Tamil or Devanagari vowel signs.
    text = re.sub(r"\s+", " ", re.sub(r"[.,!?;:\"“”‘’()\[\]।॥-]", " ", utterance.lower())).strip()
    if not text or len(text.split()) > 4:
        return False
    yes = {w.lower() for w in langs.get(lang_code).yes_words} | {w.lower() for w in langs.LANGS["en"].yes_words}
    fillers = {"है", "जी", "it", "is", "that's", "that", "தான்", "sir", "madam"}
    words = text.split()
    return text in yes or (any(w in yes for w in words) and all(w in yes or w in fillers for w in words))
