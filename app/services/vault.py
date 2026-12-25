import os
from cryptography.fernet import Fernet, InvalidToken
from app.core.config import settings

class TokenVault:
    """Encrypted in-process demo vault. Production deployments should use KMS-backed storage."""
    def __init__(self) -> None:
        key = settings.token_vault_key.encode() if settings.token_vault_key else Fernet.generate_key()
        self._fernet = Fernet(key)
        self._values: dict[str, bytes] = {}

    def put(self, token: str, value: str) -> None:
        self._values[token] = self._fernet.encrypt(value.encode())

    def get(self, token: str) -> str | None:
        encrypted = self._values.get(token)
        if encrypted is None:
            return None
        try:
            return self._fernet.decrypt(encrypted).decode()
        except InvalidToken:
            return None

vault = TokenVault()
