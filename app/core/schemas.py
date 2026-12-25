from typing import Literal
from pydantic import BaseModel, Field

PIICategory = Literal["PERSON", "EMAIL", "PHONE", "AADHAAR", "PAN", "IP_ADDRESS", "ADDRESS", "DATE_OF_BIRTH", "BANK_ACCOUNT"]
Action = Literal["allow", "redact", "mask", "tokenize", "block"]

class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=100_000)

class ChatRequest(BaseModel):
    provider: Literal["openai", "gemini"] = "openai"
    model: str = "gpt-4o-mini"
    messages: list[Message] = Field(min_length=1, max_length=100)
    policy: str = "default"
    purpose: str = Field(default="general_assistance", max_length=120)
    temperature: float = Field(default=0.2, ge=0, le=2)

class Detection(BaseModel):
    category: str
    start: int
    end: int
    score: float
    text: str

class ScanRequest(BaseModel):
    text: str = Field(min_length=1, max_length=100_000)

class ScanResponse(BaseModel):
    detections: list[Detection]
    sanitized_text: str
    decision: str
    request_id: str

class PolicyUpdate(BaseModel):
    name: str = "custom"
    actions: dict[str, Action]
    block_categories: list[str] = []
