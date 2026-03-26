from __future__ import annotations

from rapidfuzz import fuzz

from pkm_trade.models.schemas import MarketplaceListing, MonitoredCard
from pkm_trade.parsers.normalization import canonical_text, looks_incompatible, normalize_language


class CardMatcher:
    def __init__(self, min_name_score: int = 85) -> None:
        self.min_name_score = min_name_score

    def match_score(self, card: MonitoredCard, listing: MarketplaceListing) -> float:
        if looks_incompatible(listing.title):
            return 0.0

        name_score = fuzz.token_set_ratio(canonical_text(card.name), canonical_text(listing.title))
        if name_score < self.min_name_score:
            return 0.0

        normalized_lang = normalize_language(listing.language) if listing.language else None
        if normalized_lang is None or normalized_lang != card.language:
            return 0.0

        if listing.condition is None or listing.condition != card.condition:
            return 0.0

        confidence = name_score / 100.0
        if listing.card_number:
            confidence = min(1.0, confidence + 0.03)
        if listing.set_name:
            confidence = min(1.0, confidence + 0.02)
        return confidence

    def best_matches(self, card: MonitoredCard, listings: list[MarketplaceListing]) -> list[MarketplaceListing]:
        scored: list[tuple[float, MarketplaceListing]] = []
        for listing in listings:
            score = self.match_score(card, listing)
            if score > 0:
                listing.confidence = score
                scored.append((score, listing))

        return [item for _, item in sorted(scored, key=lambda pair: (pair[1].price, -pair[0]))]
