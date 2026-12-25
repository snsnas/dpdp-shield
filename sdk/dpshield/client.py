from typing import Any
import httpx

class PrivacyClient:
    """Small synchronous SDK. The API key is sent only to your DPDP Shield gateway."""
    def __init__(self, api_key: str, base_url: str = "http://localhost:8000", timeout: float = 60.0):
        self.base_url = base_url.rstrip("/")
        self._client = httpx.Client(base_url=self.base_url, headers={"Authorization": f"Bearer {api_key}"}, timeout=timeout)
    def scan(self, text: str) -> dict[str, Any]:
        response = self._client.post("/v1/scan", json={"text": text})
        response.raise_for_status()
        return response.json()
    def chat(self, message: str, provider: str = "openai", model: str = "gpt-4o-mini", policy: str = "default", purpose: str = "general_assistance") -> dict[str, Any]:
        response = self._client.post("/v1/chat/completions", json={"provider": provider, "model": model, "policy": policy, "purpose": purpose, "messages": [{"role": "user", "content": message}]})
        response.raise_for_status()
        return response.json()
    def close(self) -> None:
        self._client.close()
    def __enter__(self):
        return self
    def __exit__(self, *_):
        self.close()
