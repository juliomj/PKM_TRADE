import httpx
import pytest

from pkm_trade.parsers.html_parser import parse_decimal_brl
from pkm_trade.utils.http_client import CachedHttpClient


def test_parser_breaking_input_returns_none() -> None:
    assert parse_decimal_brl("sem-preco") is None


def test_retry_and_rate_limiting(monkeypatch: pytest.MonkeyPatch) -> None:
    client = CachedHttpClient()
    calls = {"count": 0}

    def fake_get(*args, **kwargs):
        calls["count"] += 1
        if calls["count"] < 3:
            raise httpx.ConnectError("temporary", request=httpx.Request("GET", "https://x"))

        class Resp:
            text = "ok"

            @staticmethod
            def raise_for_status() -> None:
                return None

        return Resp()

    monkeypatch.setattr(client.client, "get", fake_get)
    text = client.get("https://x")
    assert text == "ok"
    assert calls["count"] == 3
