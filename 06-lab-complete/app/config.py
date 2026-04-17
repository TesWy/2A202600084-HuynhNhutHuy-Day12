"""Centralized environment-driven settings for the production agent service."""

from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables and `.env`."""

    OPENAI_API_KEY: str = ""
    GOOGLE_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    LLM_MODEL: str = "gpt-4o-mini"
    JUDGE_MODEL: str = "gpt-4o-mini"
    AGENT_API_KEY: str = "dev-secret-key"
    RATE_LIMIT_RPM: int = 10
    COST_BUDGET_USD: float = 10.0
    REDIS_URL: str = "redis://redis:6379/0"
    LOG_LEVEL: str = "INFO"
    DEBUG: str = "false"
    HOST: str = "0.0.0.0"
    ENVIRONMENT: str = "production"
    ALLOWED_ORIGINS: list[str] = ["*"]
    PORT: int = 8080
    APP_VERSION: str = "1.0.0"

    @property
    def app_name(self) -> str:
        return "Production Agent Secure"

    @property
    def app_version(self) -> str:
        return self.APP_VERSION

    @property
    def agent_api_key(self) -> str:
        return self.AGENT_API_KEY

    @property
    def rate_limit_per_minute(self) -> int:
        return self.RATE_LIMIT_RPM

    @property
    def daily_budget_usd(self) -> float:
        return self.COST_BUDGET_USD

    @property
    def llm_model(self) -> str:
        return self.LLM_MODEL

    @property
    def openai_api_key(self) -> str:
        return self.OPENAI_API_KEY

    @property
    def debug(self) -> bool:
        return str(self.DEBUG).strip().lower() in {"1", "true", "yes", "on", "debug"}

    @property
    def host(self) -> str:
        return self.HOST

    @property
    def port(self) -> int:
        return self.PORT

    @property
    def environment(self) -> str:
        return self.ENVIRONMENT

    @property
    def allowed_origins(self) -> list[str]:
        return self.ALLOWED_ORIGINS

    @property
    def effective_api_key(self) -> str:
        """Returns a compatibility API key if an external provider is ever enabled."""

        return self.OPENAI_API_KEY or self.GOOGLE_API_KEY or self.GEMINI_API_KEY

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
