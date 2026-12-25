import httpx
from fastapi import HTTPException
from app.core.config import settings

async def complete(provider: str, model: str, messages: list[dict], temperature: float) -> dict:
    timeout = httpx.Timeout(45.0, connect=5.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        if provider == "openai":
            if not settings.openai_api_key:
                raise HTTPException(503, "OPENAI_API_KEY is not configured")
            response = await client.post("https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                json={"model": model, "messages": messages, "temperature": temperature})
            response.raise_for_status()
            data = response.json()
            return {"provider": provider, "model": data.get("model", model), "content": data["choices"][0]["message"]["content"]}
        if provider == "gemini":
            if not settings.gemini_api_key:
                raise HTTPException(503, "GEMINI_API_KEY is not configured")
            contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]} for m in messages if m["role"] != "system"]
            system = "\n".join(m["content"] for m in messages if m["role"] == "system")
            payload = {"contents": contents, "generationConfig": {"temperature": temperature}}
            if system:
                payload["systemInstruction"] = {"parts": [{"text": system}]}
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={settings.gemini_api_key}"
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            content = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
            return {"provider": provider, "model": model, "content": content}
    raise HTTPException(400, "Unsupported provider")
