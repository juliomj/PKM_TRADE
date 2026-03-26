from __future__ import annotations

from abc import ABC, abstractmethod

from pkm_trade.models.schemas import MarketplaceListing, MonitoredCard


class MarketplaceConnector(ABC):
    name: str

    @abstractmethod
    def search(self, card: MonitoredCard) -> list[MarketplaceListing]:
        raise NotImplementedError
