from dataclasses import dataclass
from app.core.schemas import Detection

DEFAULT_ACTIONS = {
    "EMAIL": "redact", "PHONE": "redact", "AADHAAR": "block", "PAN": "redact",
    "IP_ADDRESS": "mask", "BANK_ACCOUNT": "block", "PERSON": "redact",
    "ADDRESS": "redact", "DATE_OF_BIRTH": "redact",
}

@dataclass
class PolicyResult:
    text: str
    decision: str
    redacted_count: int

class PolicyEngine:
    def apply(self, text: str, detections: list[Detection], policy: str = "default") -> PolicyResult:
        actions = DEFAULT_ACTIONS
        if policy == "strict":
            actions = {**DEFAULT_ACTIONS, "EMAIL": "block", "PHONE": "block", "PAN": "block", "IP_ADDRESS": "block"}
        if policy not in {"default", "strict"}:
            raise ValueError(f"Unknown policy: {policy}")
        if any(actions.get(d.category, "redact") == "block" for d in detections):
            return PolicyResult(text="", decision="blocked", redacted_count=0)
        output = text
        for d in sorted(detections, key=lambda x: x.start, reverse=True):
            action = actions.get(d.category, "redact")
            if action == "allow":
                continue
            replacement = f"[{d.category}_REDACTED]"
            if action == "mask":
                replacement = "*" * max(4, min(len(d.text), 12))
            output = output[:d.start] + replacement + output[d.end:]
        return PolicyResult(text=output, decision="redacted" if detections else "allowed", redacted_count=len(detections))
