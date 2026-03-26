from __future__ import annotations

from decimal import Decimal, InvalidOperation
import re

from bs4 import BeautifulSoup


def parse_decimal_brl(raw: str) -> Decimal | None:
    cleaned = re.sub(r"[^\d,]", "", raw or "")
    if not cleaned:
        return None
    try:
        return Decimal(cleaned.replace(".", "").replace(",", "."))
    except (InvalidOperation, ValueError):
        return None


def parse_html_document(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "lxml")
