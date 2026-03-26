from __future__ import annotations

from pkm_trade.config.settings import settings
from pkm_trade.connectors.base import MarketplaceConnector
from pkm_trade.models.schemas import MarketplaceListing, MonitoredCard
from pkm_trade.parsers.html_parser import parse_decimal_brl, parse_html_document
from pkm_trade.parsers.normalization import normalize_condition, normalize_language
from pkm_trade.utils.http_client import CachedHttpClient


class MypCardsConnector(MarketplaceConnector):
    name = "MYP"

    def __init__(self, http_client: CachedHttpClient) -> None:
        self.http = http_client

    def search(self, card: MonitoredCard) -> list[MarketplaceListing]:
        html = self.http.get(settings.myp_search_url, params={"q": card.name})
        soup = parse_html_document(html)
        listings: list[MarketplaceListing] = []

        for item in soup.select(".product, .search-result, .card-item"):
            title_el = item.select_one(".name, .title, a")
            price_el = item.select_one(".price, .amount")
            link_el = item.select_one("a[href]")
            if not (title_el and price_el and link_el):
                continue

            price = parse_decimal_brl(price_el.get_text(" ", strip=True))
            if price is None:
                continue

            url = link_el.get("href")
            if not url:
                continue
            if url.startswith("/"):
                url = f"https://mypcards.com{url}"

            lang_text = (item.select_one(".language, .idioma") or title_el).get_text(" ", strip=True)
            cond_text = (item.select_one(".condition, .estado") or title_el).get_text(" ", strip=True)

            listings.append(
                MarketplaceListing(
                    marketplace=self.name,
                    title=title_el.get_text(" ", strip=True),
                    price=price,
                    url=url,
                    language=normalize_language(lang_text),
                    condition=normalize_condition(cond_text),
                    card_number=(item.select_one(".number") or None).get_text(" ", strip=True)
                    if item.select_one(".number")
                    else None,
                    set_name=(item.select_one(".edition, .set") or None).get_text(" ", strip=True)
                    if item.select_one(".edition, .set")
                    else None,
                )
            )

        return listings
