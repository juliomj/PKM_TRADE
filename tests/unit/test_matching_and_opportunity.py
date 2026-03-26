from decimal import Decimal

from pkm_trade.matching.card_matcher import CardMatcher
from pkm_trade.models.enums import CardCondition, OpportunityFlag, OpportunityStatus
from pkm_trade.models.schemas import MarketplaceListing, MonitoredCard, PriceSummary
from pkm_trade.services.opportunity_detection import OpportunityDetectionService


def make_card(language: str = "Português", condition: CardCondition = CardCondition.NM) -> MonitoredCard:
    return MonitoredCard(row_number=2, name="Pikachu V", language=language, condition=condition, enabled=True)


def test_name_equal_but_different_language_not_match() -> None:
    card = make_card(language="Português")
    listing = MarketplaceListing(
        marketplace="LIGA",
        title="Pikachu V",
        price=Decimal("10"),
        url="https://example.com/1",
        language="Inglês",
        condition=CardCondition.NM,
    )
    assert CardMatcher().match_score(card, listing) == 0.0


def test_same_name_same_language_different_condition_not_match() -> None:
    card = make_card(condition=CardCondition.NM)
    listing = MarketplaceListing(
        marketplace="MYP",
        title="Pikachu V",
        price=Decimal("10"),
        url="https://example.com/2",
        language="Português",
        condition=CardCondition.MP,
    )
    assert CardMatcher().match_score(card, listing) == 0.0


def test_opportunity_true_false_tie() -> None:
    service = OpportunityDetectionService()
    card = make_card()

    yes = service.detect(
        card,
        PriceSummary(min_price=Decimal("30"), min_confidence=0.9),
        PriceSummary(min_price=Decimal("20"), min_confidence=0.9),
    )
    assert yes.opportunity == OpportunityFlag.YES

    no = service.detect(
        card,
        PriceSummary(min_price=Decimal("20"), min_confidence=0.9),
        PriceSummary(min_price=Decimal("25"), min_confidence=0.9),
    )
    assert no.opportunity == OpportunityFlag.NO

    tie = service.detect(
        card,
        PriceSummary(min_price=Decimal("20"), min_confidence=0.9),
        PriceSummary(min_price=Decimal("20"), min_confidence=0.9),
    )
    assert tie.opportunity == OpportunityFlag.NO


def test_ambiguous_result_when_confidence_low() -> None:
    service = OpportunityDetectionService()
    card = make_card()
    ambiguous = service.detect(
        card,
        PriceSummary(min_price=Decimal("20"), min_confidence=0.4),
        PriceSummary(min_price=Decimal("10"), min_confidence=0.5),
    )
    assert ambiguous.status == OpportunityStatus.AMBIGUOUS
