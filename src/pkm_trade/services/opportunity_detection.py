from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from pkm_trade.config.settings import settings
from pkm_trade.models.enums import BestSource, OpportunityFlag, OpportunityStatus
from pkm_trade.models.schemas import ComparisonResult, MonitoredCard, PriceSummary


class OpportunityDetectionService:
    def detect(self, card: MonitoredCard, liga: PriceSummary, myp: PriceSummary) -> ComparisonResult:
        result = ComparisonResult(
            row_number=card.row_number,
            name=card.name,
            language=card.language,
            condition=card.condition,
            liga_price=liga.min_price,
            liga_url=liga.min_price_url,
            myp_price=myp.min_price,
            myp_url=myp.min_price_url,
            updated_at=datetime.now(timezone.utc),
            confidence_match=min((liga.min_confidence or 0.0), (myp.min_confidence or 0.0)),
        )

        if result.liga_price is None or result.myp_price is None:
            result.status = OpportunityStatus.INSUFFICIENT_DATA
            result.opportunity = OpportunityFlag.INSUFFICIENT
            return result

        if result.confidence_match < 0.6:
            result.status = OpportunityStatus.AMBIGUOUS
            result.opportunity = OpportunityFlag.INSUFFICIENT
            return result

        result.difference_brl = result.liga_price - result.myp_price
        result.difference_pct = (result.difference_brl / result.liga_price * Decimal("100")).quantize(Decimal("0.01"))

        if result.myp_price < result.liga_price and float(result.difference_pct) >= settings.minimum_discount_pct:
            result.opportunity = OpportunityFlag.YES
            result.status = OpportunityStatus.OK
            result.best_source = BestSource.MYP
        else:
            result.opportunity = OpportunityFlag.NO
            result.status = OpportunityStatus.OK
            if result.myp_price > result.liga_price:
                result.best_source = BestSource.LIGA
            elif result.myp_price == result.liga_price:
                result.best_source = BestSource.TIE
            else:
                result.best_source = BestSource.MYP

        return result
