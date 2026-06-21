import httpx

from offer_map.config import settings
from offer_map.discovery import SearchHit, hits_to_offers
from offer_map.marketplaces import build_google_query
from offer_map.providers.base import DiscoveryProvider, ProviderOffer


class GoogleSearchDiscoveryProvider(DiscoveryProvider):
    """Find offers via Google Custom Search — no marketplace API partnerships."""

    def supports_location(self, location: str) -> bool:
        return location.upper() == "BR"

    def discover_offers(
        self,
        *,
        product_query: str,
        location: str,
        marketplace_ids: list[str],
    ) -> list[ProviderOffer]:
        if not settings.google_api_key or not settings.google_cse_id:
            raise RuntimeError(
                "Google discovery requires OFFER_MAP_GOOGLE_API_KEY and OFFER_MAP_GOOGLE_CSE_ID"
            )

        query = build_google_query(product_query=product_query, marketplace_ids=marketplace_ids)
        hits = self._search(query)
        return hits_to_offers(
            hits,
            allowed_marketplace_ids=marketplace_ids,
            location=location,
        )

    def _search(self, query: str) -> list[SearchHit]:
        params = {
            "key": settings.google_api_key,
            "cx": settings.google_cse_id,
            "q": query,
            "num": min(max(settings.google_results_per_query, 1), 10),
            "gl": "br",
            "hl": "pt-BR",
            "safe": "active",
        }
        with httpx.Client(timeout=20.0) as client:
            response = client.get(
                "https://www.googleapis.com/customsearch/v1",
                params=params,
            )
            response.raise_for_status()
            payload = response.json()

        hits: list[SearchHit] = []
        for index, item in enumerate(payload.get("items", []), start=1):
            hits.append(
                SearchHit(
                    rank=index,
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                )
            )
        return hits
