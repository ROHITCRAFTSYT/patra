import pytest

from patra import readback


def test_id_is_cleaned_and_upper_cased():
    assert readback.normalise("number_id", " 04-213 7781 a ") == "04-2137781A"


def test_tamil_and_devanagari_digits_become_ascii():
    assert readback.normalise("number_id", "௦௪௨") == "042"
    assert readback.normalise("phone", "९८४१०१२३४५") == "9841012345"


def test_phone_drops_country_code():
    assert readback.normalise("phone", "+91 98410 12345") == "9841012345"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("₹1,240.00", "1240"), ("Rs. 1,24,000", "124000"), ("amount 99.50 only", "99.50")],
)
def test_amounts(raw, expected):
    assert readback.normalise("amount", raw) == expected


@pytest.mark.parametrize(("raw", "expected"), [("2026-12-05", "2026-12-05"), ("05/12/2026", "2026-12-05"), ("5.12.2026", "2026-12-05")])
def test_dates_are_day_first(raw, expected):
    assert readback.normalise("date", raw) == expected


def test_bad_values_raise():
    for kind, value in (("amount", "nothing"), ("date", "2026-02-31"), ("number_id", "--"), ("phone", "x")):
        with pytest.raises(ValueError):
            readback.normalise(kind, value)


def test_indian_grouping():
    assert readback.indian_grouping("124000") == "1,24,000"
    assert readback.indian_grouping("12345678.50") == "1,23,45,678.50"
    assert readback.indian_grouping("999") == "999"


def test_id_is_spelled_digit_by_digit_in_tamil():
    spoken = readback.spell("number_id", "0421", "ta")
    assert spoken == "பூஜ்ஜியம் நான்கு இரண்டு, ஒன்று"


def test_date_is_spoken_with_local_month():
    assert readback.spell("date", "2026-12-05", "hi") == "5 दिसंबर 2026"
    assert readback.spell("date", "2026-12-05", "ta") == "5 டிசம்பர் 2026"


def test_untested_language_falls_back_to_digits():
    assert readback.spell("phone", "9841012345", "te") == "9 8 4 1 0, 1 2 3 4 5"


def test_prompt_ends_with_question():
    assert readback.prompt("Amount", "amount", "1240", "en") == "Amount: rupees 1,240. Is that right?"


def test_spoken_digits_to_text():
    assert readback.spoken_digits_to_text("zero four two one") == "0421"
    assert readback.spoken_digits_to_text("ஒன்று இரண்டு மூன்று") == "123"
    assert readback.spoken_digits_to_text("double five six") == "556"


@pytest.mark.parametrize(
    ("text", "lang", "yes"),
    [
        ("சரி", "ta", True),
        ("ஆமா சரி", "ta", True),
        ("हाँ सही है", "hi", True),
        ("Yes.", "en", True),
        ("no it is 0421", "en", False),
        ("", "en", False),
    ],
)
def test_is_yes(text, lang, yes):
    assert readback.is_yes(text, lang) is yes


def test_display():
    assert readback.display("amount", "124000") == "₹1,24,000"
    assert readback.display("date", "2026-12-05") == "05 Dec 2026"
    assert readback.display("phone", "9841012345") == "98410 12345"


@pytest.mark.parametrize("raw", ["20 November 2026", "November 20, 2026", "20th Nov 2026", "20 நவம்பர் 2026", "20 नवंबर 2026"])
def test_spoken_dates(raw):
    assert readback.normalise("date", raw) == "2026-11-20"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("20-Nov-2026", "2026-11-20"), ("20/Nov/2026", "2026-11-20"), ("20.11.26", "2026-11-20"), ("Sept 3, 2026", "2026-09-03")],
)
def test_common_indian_date_forms(raw, expected):
    assert readback.normalise("date", raw) == expected


def test_month_words_need_a_real_prefix():
    assert readback.parse_date("20 Marketing 2026") is None


def test_ids_keep_printed_separators_and_are_read_by_segment():
    assert readback.normalise("number_id", "INV-2026-27/0045") == "INV-2026-27/0045"
    assert readback.spell("number_id", "04-213", "en") == "zero four, two one three"


def test_lakh_and_spoken_point_amounts():
    assert readback.normalise("amount", "1.5 lakh") == "150000"
    assert readback.normalise("amount", readback.spoken_digits_to_text("four five two zero point five zero")) == "4520.50"
