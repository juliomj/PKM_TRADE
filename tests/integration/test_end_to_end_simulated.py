from decimal import Decimal
from pathlib import Path

from pkm_trade.connectors.liga_pokemon import LigaPokemonConnector
from pkm_trade.connectors.myp_cards import MypCardsConnector
from pkm_trade.matching.card_matcher import CardMatcher
from pkm_trade.models.enums import CardCondition, OpportunityFlag
from pkm_trade.models.schemas import MonitoredCard
from pkm_trade.services.opportunity_detection import OpportunityDetectionService
from pkm_trade.services.price_comparison import PriceComparisonService


class FakeHttp:
    def __init__(self, liga_html: str, myp_html: str):
        self.liga_html = liga_html
        self.myp_html = myp_html

    def get(self, url: str, params=None) -> str:
        if "liga" in url:
            return self.liga_html
        return self.myp_html


def test_simulated_batch_flow() -> None:
    liga_html = Path("tests/fixtures/liga_sample.html").read_text()
    myp_html = Path("tests/fixtures/myp_sample.html").read_text()
    fake_http = FakeHttp(liga_html, myp_html)

    card = MonitoredCard(row_number=2, name="Pikachu V", language="Português", condition=CardCondition.NM, enabled=True)
    liga = LigaPokemonConnector(fake_http)
    myp = MypCardsConnector(fake_http)
    price = PriceComparisonService(CardMatcher())
    detector = OpportunityDetectionService()

    liga_summary = price.summarize(card, liga.search(card))
    myp_summary = price.summarize(card, myp.search(card))
    result = detector.detect(card, liga_summary, myp_summary)

    assert liga_summary.min_price == Decimal("20")
    assert myp_summary.min_price == Decimal("18")
    assert result.opportunity == OpportunityFlag.YES


def test_card_exists_in_one_site_only() -> None:
    card = MonitoredCard(row_number=2, name="Mewtwo", language="Português", condition=CardCondition.NM, enabled=True)
    detector = OpportunityDetectionService()
    result = detector.detect(card, liga=type("S", (), {"min_price": Decimal("100"), "min_price_url": None, "min_confidence": 0.9})(), myp=type("S", (), {"min_price": None, "min_price_url": None, "min_confidence": 0.0})())
    assert result.opportunity == OpportunityFlag.INSUFFICIENT
