from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, HttpUrl

from pkm_trade.models.enums import BestSource, CardCondition, OpportunityFlag, OpportunityStatus


class MonitoredCard(BaseModel):
    row_number: int
    name: str
    language: str
    condition: CardCondition
    enabled: bool = True


class MarketplaceListing(BaseModel):
    marketplace: str
    title: str
    price: Decimal
    url: HttpUrl
    language: str | None = None
    condition: CardCondition | None = None
    card_number: str | None = None
    set_name: str | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    raw: dict[str, str] = Field(default_factory=dict)


class PriceSummary(BaseModel):
    min_price: Decimal | None = None
    min_price_url: HttpUrl | None = None
    avg_price: Decimal | None = None
    median_price: Decimal | None = None
    total_valid: int = 0
    min_confidence: float | None = None


class ComparisonResult(BaseModel):
    row_number: int | None = None
    name: str
    language: str
    condition: CardCondition
    liga_price: Decimal | None = None
    liga_url: HttpUrl | None = None
    myp_price: Decimal | None = None
    myp_url: HttpUrl | None = None
    difference_brl: Decimal | None = None
    difference_pct: Decimal | None = None
    opportunity: OpportunityFlag = OpportunityFlag.INSUFFICIENT
    best_source: BestSource = BestSource.UNDEFINED
    status: OpportunityStatus = OpportunityStatus.INSUFFICIENT_DATA
    updated_at: datetime
    confidence_match: float = 0.0


class RunSummary(BaseModel):
    run_id: str
    started_at: datetime
    finished_at: datetime
    total_rows: int
    processed_rows: int
    opportunities: int
    errors: int
