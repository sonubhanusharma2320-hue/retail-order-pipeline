from app.locales.translator import get_message


def test_english_translation():
    assert get_message("payment_successful", "en") == "Payment successful!"


def test_hindi_translation():
    assert get_message("payment_successful", "hi") == "भुगतान सफल रहा!"


def test_gujarati_translation():
    assert get_message("payment_successful", "gu") == "ચુકવણી સફળ રહી!"


def test_invalid_language_fallback():
    assert get_message("payment_successful", "fr") == "Payment successful!"


def test_unknown_key_fallback():
    assert get_message("unknown_message", "en") == "unknown_message"
