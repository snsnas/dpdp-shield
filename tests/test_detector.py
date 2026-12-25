from app.services.detector import detect

def test_detects_email_phone_pan_and_aadhaar():
    text = "Mail a@b.com, call 9876543210, PAN ABCDE1234F, Aadhaar 1234 5678 9012"
    found = detect(text)
    categories = {d.category for d in found}
    assert {"EMAIL", "PHONE", "PAN", "AADHAAR"}.issubset(categories)

def test_no_detection_for_normal_text():
    assert detect("Please summarize this public article.") == []
