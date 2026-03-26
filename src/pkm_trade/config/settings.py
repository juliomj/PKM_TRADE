from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    google_sheet_id: str = Field(default="")
    google_credentials_path: str = Field(default="credentials/service_account.json")
    google_monitor_sheet: str = Field(default="monitoramento")
    google_history_sheet: str = Field(default="historico")
    google_logs_sheet: str = Field(default="execucoes")

    user_agent: str = Field(default="pkm-trade-monitor/0.1")
    request_timeout_seconds: float = Field(default=20.0)
    rate_limit_per_second: float = Field(default=1.5)
    cache_ttl_seconds: int = Field(default=300)

    liga_search_url: str = Field(default="https://www.ligapokemon.com.br/?view=cards/search")
    myp_search_url: str = Field(default="https://mypcards.com/search")

    minimum_discount_pct: float = Field(default=0.0)
    run_hours_utc: str = Field(default="03,15")


settings = Settings()
