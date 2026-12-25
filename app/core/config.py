from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DPDP_SHIELD_", env_file=".env", extra="ignore")
    env: str = "development"
    log_level: str = "INFO"
    api_keys: str = "dev-key-change-me:demo-tenant"
    token_vault_key: str = ""
    openai_api_key: str = ""
    gemini_api_key: str = ""
    cors_origins: str = "http://localhost:5173"

    def tenants(self) -> dict[str, str]:
        result = {}
        for entry in self.api_keys.split(","):
            if ":" in entry:
                key, tenant = entry.strip().split(":", 1)
                if key and tenant:
                    result[key] = tenant
        return result

settings = Settings()
