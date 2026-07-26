from data_quality_pipeline import is_email_valid, normalize_phone, quality_band, score_customer


def test_normalize_phone_removes_india_country_prefix():
    assert normalize_phone("+91 98765-43210") == "9876543210"


def test_email_validation_rejects_malformed_address():
    assert is_email_valid("analyst@example.com")
    assert not is_email_valid("analyst.example.com")


def test_quality_band_thresholds_are_stable():
    assert quality_band(95) == "Green"
    assert quality_band(75) == "Amber"
    assert quality_band(40) == "Red"


def test_verified_complete_customer_scores_highest():
    row = {
        "email": "analyst@example.com",
        "phone": "9876543210",
        "kyc_status": "Verified",
        "city": "Bengaluru",
        "state": "KA",
        "segment": "Enterprise",
    }
    assert score_customer(row) == 100
