import uuid
import httpx
from fastapi import APIRouter, Depends, HTTPException
from app.core.auth import authenticate
from app.core.schemas import ChatRequest, ScanRequest, ScanResponse
from app.services.detector import detect
from app.services.policy import PolicyEngine
from app.services.metrics import metrics
from app.services.llm import complete

router = APIRouter()
engine = PolicyEngine()

@router.post("/v1/scan", response_model=ScanResponse)
async def scan(payload: ScanRequest, tenant: str = Depends(authenticate)):
    request_id = str(uuid.uuid4())
    detections = detect(payload.text)
    result = engine.apply(payload.text, detections)
    metrics.record(tenant, result.decision, [d.category for d in detections])
    return ScanResponse(detections=detections, sanitized_text=result.text, decision=result.decision, request_id=request_id)

@router.post("/v1/chat/completions")
async def chat(payload: ChatRequest, tenant: str = Depends(authenticate)):
    request_id = str(uuid.uuid4())
    safe_messages = []
    all_categories: list[str] = []
    # Scan every role, including system and tool-like context, before provider transmission.
    for message in payload.messages:
        detections = detect(message.content)
        all_categories.extend(d.category for d in detections)
        result = engine.apply(message.content, detections, payload.policy)
        if result.decision == "blocked":
            metrics.record(tenant, "blocked", all_categories)
            raise HTTPException(422, detail={"code": "PII_POLICY_BLOCK", "request_id": request_id, "message": "Request blocked by privacy policy"})
        safe_messages.append({"role": message.role, "content": result.text})
    metrics.record(tenant, "redacted" if all_categories else "allowed", all_categories)
    try:
        response = await complete(payload.provider, payload.model, safe_messages, payload.temperature)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(502, "LLM provider returned an error") from exc
    except httpx.RequestError as exc:
        raise HTTPException(502, "Could not reach LLM provider") from exc
    # Inspect model output before returning it to the calling application. Never restore PII by default.
    output_detections = detect(response["content"])
    output_policy = engine.apply(response["content"], output_detections, payload.policy)
    if output_policy.decision == "blocked":
        raise HTTPException(502, detail={"code": "LLM_OUTPUT_BLOCKED", "request_id": request_id, "message": "Model output blocked by privacy policy"})
    response["content"] = output_policy.text
    response["request_id"] = request_id
    response["privacy"] = {"input_detections": len(all_categories), "output_detections": len(output_detections), "input_categories": sorted(set(all_categories))}
    return response

@router.get("/v1/admin/metrics")
async def admin_metrics(tenant: str = Depends(authenticate)):
    return {"tenant": tenant, **metrics.snapshot(tenant)}
