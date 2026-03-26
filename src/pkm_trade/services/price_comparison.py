from __future__ import annotations

from decimal import Decimal
from statistics import median

from pkm_trade.matching.card_matcher import CardMatcher
from pkm_trade.models.schemas import MarketplaceListing, MonitoredCard, PriceSummary


class PriceComparisonService:
    def __init__(self, matcher: CardMatcher) -> None:
        self.matcher = matcher

    def summarize(self, card: MonitoredCard, listings: list[MarketplaceListing]) -> PriceSummary:
        matched = self.matcher.best_matches(card, listings)
        if not matched:
            return PriceSummary()

        prices = [float(item.price) for item in matched]
        return PriceSummary(
            min_price=matched[0].price,
            min_price_url=matched[0].url,
            avg_price=Decimal(str(round(sum(prices) / len(prices), 2))),
            median_price=Decimal(str(round(median(prices), 2))),
            total_valid=len(matched),
            min_confidence=min(item.confidence for item in matched),
        )
