from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderOffer:
    provider: str
    source_type: str  # marketplace | manufacturer | web
    external_id: str
    title: str
    url: str
    price: float
    currency: str
    in_stock: bool
    ships_to: str
    is_promotion: bool = False
    promotion_label: str | None = None
    search_rank: int | None = None
    discovered_via: str = "google_search"


class DiscoveryProvider:
    name: str = "google_search"

    def supports_location(self, location: str) -> bool:
        raise NotImplementedError

    def discover_offers(
        self,
        *,
        product_query: str,
        location: str,
        marketplace_ids: list[str],
    ) -> list[ProviderOffer]:
        raise NotImplementedError
