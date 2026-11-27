from patra import scam

FAKE_ARREST = """CYBER CRIME CELL - NOTICE. Your Aadhaar is linked to money laundering. You are under DIGITAL ARREST.
Join the video call with Inspector Sharma on WhatsApp 9876543210. Pay the security amount of Rs 49,000 to
verify.cbi@okaxis within 2 hours. Do not tell your family or bank about this investigation."""

REAL_BILL = """Kaveri Power Distribution Ltd. Disconnection notice. Consumer No. 042-137-781. Arrears Rs 1,240.
Pay by 05-12-2026 at the section office or at https://kpdl.tn.gov.in/pay to avoid disconnection."""


def test_fake_arrest_fires_several_likely_scam_rules():
    ids = {r.id for r in scam.check(FAKE_ARREST)}
    assert {"digital_arrest", "pay_to_personal_upi", "secrecy", "short_deadline_threat"} <= ids
    assert scam.level_of(scam.check(FAKE_ARREST)) == "likely_scam"


def test_rules_are_sorted_most_serious_first():
    levels = [r.level for r in scam.check(FAKE_ARREST)]
    assert levels == sorted(levels, key=lambda lv: -scam.LEVELS.index(lv))


def test_real_bill_has_no_signs():
    assert scam.check(REAL_BILL) == []
    assert scam.level_of([]) == "no_signs"


def test_otp_request():
    assert [r.id for r in scam.check("Please share the OTP sent to your mobile to update KYC")] == ["share_otp"]


def test_odd_link_but_gov_link_is_fine():
    assert any(r.id == "shortened_or_odd_link" for r in scam.check("Update now: http://eb-bill-update.in/login"))
    assert scam.check("Pay online at https://www.tnebltd.gov.in/billpay") == []


def test_stricter_never_downgrades():
    assert scam.stricter("no_signs", "likely_scam") == "likely_scam"
    assert scam.stricter("likely_scam", "no_signs") == "likely_scam"
    assert scam.stricter("bogus", "no_signs") == "suspicious"


def test_reason_is_localised_with_english_fallback():
    rule = scam.check(FAKE_ARREST)[0]
    assert scam.reason(rule, "ta") == rule.ta
    assert scam.reason(rule, "te") == rule.en


GENUINE_LINES = [
    "Never share your OTP, PIN or CVV with anyone, including bank staff.",
    "Do not tell anyone your PIN or OTP.",
    "Please provide your PIN code and address for delivery.",
    "For help write to support@paytm.com or call 0120-4456456.",
    "As per RBI guidelines, please pay the premium by 10-12-2026.",
    "Your refund will be credited within 24 hours of approval.",
    "Pay online at https://billdesk.com/pay or https://www.tnebnet.org/qwp",
    "Emergency Department (ED) visit. Please pay at the billing counter.",
]


def test_genuine_paper_lines_do_not_fire():
    for line in GENUINE_LINES:
        assert scam.check(line) == [], line


def test_rules_see_through_line_breaks():
    assert {"agency_pay_now"} <= {r.id for r in scam.check("CBI officer notice.\nYou must pay\n the security amount")}
    assert {"digital_arrest"} <= {r.id for r in scam.check("arrest warrant issued.\nJoin the video call now")}


def test_gov_in_lookalike_host_is_flagged():
    assert any(r.id == "shortened_or_odd_link" for r in scam.check("Verify at https://sbi.gov.in.kyc-update.com/login"))
    assert scam.check("Visit www.cybercrime.gov.in to report") == []


def test_pay_within_hours_is_a_threat():
    assert any(r.id == "short_deadline_threat" for r in scam.check("Pay Rs 5,000 within 2 hours or face arrest"))
