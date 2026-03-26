from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from pkm_trade.connectors.liga_pokemon import LigaPokemonConnector
from pkm_trade.connectors.myp_cards import MypCardsConnector
from pkm_trade.logging_utils.logger import get_logger
from pkm_trade.matching.card_matcher import CardMatcher
from pkm_trade.models.enums import OpportunityFlag
from pkm_trade.models.schemas import ComparisonResult, RunSummary
from pkm_trade.services.opportunity_detection import OpportunityDetectionService
from pkm_trade.services.price_comparison import PriceComparisonService
from pkm_trade.services.sheet_sync import GoogleSheetsService
from pkm_trade.utils.http_client import CachedHttpClient


class MonitorService:
    def __init__(self, sheet_service: GoogleSheetsService | None = None) -> None:
        self.logger = get_logger("monitor")
        http_client = CachedHttpClient()
        self.sheet = sheet_service or GoogleSheetsService()
        self.liga = LigaPokemonConnector(http_client)
        self.myp = MypCardsConnector(http_client)
        self.price_service = PriceComparisonService(CardMatcher())
        self.opportunity_service = OpportunityDetectionService()

    def run_once(self) -> tuple[list[ComparisonResult], RunSummary]:
        start = datetime.now(timezone.utc)
        run_id = str(uuid4())
        cards = self.sheet.read_monitored_cards()
        results: list[ComparisonResult] = []
        errors = 0

        for card in cards:
            try:
                liga_listings = self.liga.search(card)
                myp_listings = self.myp.search(card)
                liga_summary = self.price_service.summarize(card, liga_listings)
                myp_summary = self.price_service.summarize(card, myp_listings)
                result = self.opportunity_service.detect(card, liga_summary, myp_summary)
                results.append(result)
            except Exception as exc:  # noqa: BLE001
                errors += 1
                self.logger.error("row_error", row=card.row_number, name=card.name, error=str(exc))

        self.sheet.write_results(results)
        self.sheet.append_history(results)

        summary = RunSummary(
            run_id=run_id,
            started_at=start,
            finished_at=datetime.now(timezone.utc),
            total_rows=len(cards),
            processed_rows=len(results),
            opportunities=sum(1 for item in results if item.opportunity == OpportunityFlag.YES),
            errors=errors,
        )
        self.sheet.append_run_summary(summary)
        self.logger.info("run_complete", run_id=run_id, processed=summary.processed_rows, opportunities=summary.opportunities)
        return results, summary
