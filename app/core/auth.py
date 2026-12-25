import secrets
from fastapi import Header, HTTPException, status
from app.core.config import settings

def authenticate(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer API key")
    supplied = authorization.removeprefix("Bearer ").strip()
    for key, tenant in settings.tenants().items():
        if secrets.compare_digest(supplied, key):
            return tenant
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
