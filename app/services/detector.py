import re
from dataclasses import dataclass
from app.core.schemas import Detection

@dataclass(frozen=True)
class Pattern:
    category: str
    regex: re.Pattern[str]
    score: float

# Conservative recognizers. These are signals, not proof of identity or validity.
PATTERNS = [
    Pattern("EMAIL", re.compile(r"(?<![\w.+-])[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"), .99),
    Pattern("PHONE", re.compile(r"(?<!\w)(?:\+91[ -]?)?[6-9]\d{9}(?!\w)"), .92),
    Pattern("AADHAAR", re.compile(r"(?<!\d)(?:\d{4}[ -]?){3}(?!\d)"), .82),
    Pattern("PAN", re.compile(r"(?i)(?<![A-Z0-9])[A-Z]{5}\d{4}[A-Z](?![A-Z0-9])"), .90),
    Pattern("IP_ADDRESS", re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])"), .75),
    Pattern("BANK_ACCOUNT", re.compile(r"(?i)(?:account(?:\s+number)?|a/c)\s*[:#-]?\s*(\d{9,18})"), .88),
]

def detect(text: str) -> list[Detection]:
    found: list[Detection] = []
    for pattern in PATTERNS:
        for match in pattern.regex.finditer(text):
            start, end = match.span(1) if pattern.category == "BANK_ACCOUNT" and match.lastindex else match.span()
            value = text[start:end]
            # Aadhaar format alone is not enough to establish a valid Aadhaar number.
            found.append(Detection(category=pattern.category, start=start, end=end, score=pattern.score, text=value))
    # Overlapping recognizers are resolved by retaining the longest, highest-confidence span.
    found.sort(key=lambda d: (d.start, -(d.end-d.start), -d.score))
    result: list[Detection] = []
    for item in found:
        if result and item.start < result[-1].end:
            continue
        result.append(item)
    return result
