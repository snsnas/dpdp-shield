# DPDP Shield

DPDP Shield is a privacy gateway starter for LLM applications. It scans prompts before provider transmission, applies configurable redaction/blocking policies, inspects model output, and exposes a small Python SDK and telemetry dashboard.

> **Important:** This repository is an engineering starter, not legal advice or a certification of compliance with India's Digital Personal Data Protection Act, 2023 or DPDP Rules, 2025. Detection is probabilistic/pattern-based and will produce false positives and false negatives. A real deployment needs legal review, documented purposes and lawful grounds, notices/consent where applicable, processor contracts, incident handling, access controls, retention governance, and tested operational processes.

## Architecture

- `app/`: FastAPI gateway, API-key auth, regex-based PII detection, policy engine and provider adapters. Presidio/spaCy are listed as optional dependencies for the next recognizer integration; they are not wired into this initial detector yet.
- `sdk/dpshield/`: synchronous Python SDK.
- `web/`: React telemetry dashboard.
- `tests/`: detector, policy and API tests.

## Quick start (API)

Requirements: Python 3.11+ and pip.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e '.[dev]'
cp .env.example .env
# Change the demo API key before exposing the service.
uvicorn app.main:app --reload
```

OpenAPI docs: http://localhost:8000/docs

```bash
curl -s http://localhost:8000/v1/scan \
  -H 'Authorization: Bearer dev-key-change-me' \
  -H 'Content-Type: application/json' \
  -d '{"text":"Contact me at person@example.com or 9876543210"}'
```

Aadhaar-like 12-digit groups and bank account numbers are blocked by the default policy. Emails, Indian mobile numbers and PAN-like strings are redacted. These recognizers do not validate whether an identifier is genuine.

## LLM gateway

Set `OPENAI_API_KEY` or `GEMINI_API_KEY` in `.env`. Then call `POST /v1/chat/completions` with `provider`, `model`, `messages`, `policy`, and `purpose`. The gateway scans every message before sending it to the provider and inspects the returned text before returning it. `purpose` is currently recorded as request context only; it is not a legal-basis or consent validator.

Example: `policy` can be `default` or `strict`. Strict mode blocks emails, phones, Aadhaar-like strings, PAN-like strings, IP addresses and bank-account patterns.

## Python SDK

Install the package in editable mode from the repository root, then: 

```python
from dpshield import PrivacyClient

with PrivacyClient(api_key="dev-key-change-me", base_url="http://localhost:8000") as shield:
    scan = shield.scan("Email me at person@example.com")
    print(scan["sanitized_text"])
    # Requires an LLM provider key configured on the gateway:
    # answer = shield.chat("Summarize this text", provider="openai")
```

## Dashboard

```bash
cd web
npm install
npm run dev
```

Open the Vite URL and enter the gateway URL and API key. Dashboard metrics currently live in process memory and reset on restart. They are not a durable audit log.

## Tests

```bash
pip install -e '.[dev]'
pytest -q
```

## Docker

```bash
cp .env.example .env
# Set unique secrets and provider keys in .env
docker compose up --build
```

## Security and production hardening checklist

Before handling real personal data:

- Replace demo API keys with per-tenant, revocable, hashed credentials and a managed identity system.
- Use a KMS/HSM-managed key; do not rely on the in-memory token vault.
- Replace in-memory metrics and vault with encrypted, access-controlled persistent stores and tenant-scoped retention/deletion.
- Add request size/rate limits, quotas, abuse controls, TLS termination, network egress restrictions and secret rotation.
- Configure explicit CORS origins if a browser dashboard is deployed.
- Add robust structured NER (and evaluate it on representative Indian-language and transliterated data); current recognizers are intentionally limited.
- Add validated Aadhaar/PAN/address/DOB recognizers and a human-review workflow; avoid treating regex matches as verified identity.
- Add tenant-specific policy persistence, policy versioning, approval and change audit.
- Add streaming-safe inspection, tool/function-call argument scanning, multimodal attachment scanning, RAG document ingestion scanning and output leakage tests.
- Add persistent audit events that contain metadata only, never raw prompts or detected values.
- Perform threat modeling, penetration testing, dependency scanning, backup/restore testing and independent privacy/legal review.

## Current limitations

This is a runnable foundation, not a finished enterprise privacy product. The first detector is a small set of regex recognizers (not a Presidio-backed NER pipeline), and should not be treated as comprehensive PII discovery. The initial implementation uses in-memory metrics and an in-process encrypted token vault, has a simple environment-configured API-key map, and supports text chat only. It does not currently implement consent capture, data-principal request fulfillment, legal-basis assessment, persistent deletion workflows, streaming, tool calls, RAG ingestion or a durable audit store. The API intentionally does not automatically re-identify redacted values.

## This is how the initial Dashboard will look like 
![Dashboard](images/1.jpeg)
## This is when we add some data to the model 
![Dashboard](images/2.jpeg)
## This shows the dashboard metrics when we add some data to it 
![Dashboard](images/3.jpeg)
