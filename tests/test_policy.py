from app.services.detector import detect
from app.services.policy import PolicyEngine

def test_default_policy_redacts_email():
    text = "Contact me at person@example.com"
    result = PolicyEngine().apply(text, detect(text))
    assert result.decision == "redacted"
    assert "person@example.com" not in result.text
    assert "[EMAIL_REDACTED]" in result.text

def test_default_policy_blocks_aadhaar_pattern():
    text = "ID 1234 5678 9012"
    result = PolicyEngine().apply(text, detect(text))
    assert result.decision == "blocked"

def test_strict_policy_blocks_phone():
    text = "Call 9876543210"
    result = PolicyEngine().apply(text, detect(text), "strict")
    assert result.decision == "blocked"
