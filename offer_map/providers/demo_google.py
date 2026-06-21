import hashlib
import re

from offer_map.discovery import SearchHit, hits_to_offers
from offer_map.marketplaces import MARKETPLACES, build_google_query
from offer_map.providers.base import DiscoveryProvider, ProviderOffer

# Rich demo results for a flagship product.
_FLAGSHIP_HITS: list[SearchHit] = [
    SearchHit(
        rank=1,
        title="Apple AirPods Pro (2ª geração) | Mercado Livre",
        url="https://www.mercadolivre.com.br/apple-airpods-pro-2",
        snippet="R$ 1.599,00 · Frete grátis · Em estoque",
    ),
    SearchHit(
        rank=2,
        title="AirPods Pro (2ª Geração) - Magazine Luiza",
        url="https://www.magazineluiza.com.br/apple-airpods-pro-2?utm_source=google",
        snippet="Por R$ 1.799,00 ou 10x sem juros",
    ),
    SearchHit(
        rank=3,
        title="Apple AirPods Pro (2ª Geração) : Amazon.com.br",
        url="https://www.amazon.com.br/dp/B0CHWRXH8B?tag=demo-affiliate",
        snippet="R$ 1.649,00 com entrega rápida",
    ),
    SearchHit(
        rank=4,
        title="AirPods Pro 2 Apple - Americanas",
        url="https://www.americanas.com.br/apple-airpods-pro-2",
        snippet="R$ 1.699,00 em até 10x sem juros",
    ),
    SearchHit(
        rank=5,
        title="Apple AirPods Pro 2ª Geração - Casas Bahia",
        url="https://www.casasbahia.com.br/apple-airpods-pro-2",
        snippet="Por R$ 1.749,00 · Retire na loja",
    ),
]

_FLAGSHIP_KEY = "airpods pro"


def _slug(value: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return cleaned or "produto"


def _generic_hits(product_query: str, marketplace_ids: list[str]) -> list[SearchHit]:
    digest = hashlib.sha256(product_query.encode("utf-8")).hexdigest()
    base = 400 + (int(digest[:4], 16) % 2600)
    hits: list[SearchHit] = []

    for index, marketplace_id in enumerate(marketplace_ids, start=1):
        store = MARKETPLACES[marketplace_id]
        slug = _slug(product_query)
        price = base + index * 37 + (int(digest[index : index + 2], 16) % 90)
        cents = price % 100
        whole = price // 100
        formatted = f"R$ {whole:,}".replace(",", ".") + f",{cents:02d}"
        hits.append(
            SearchHit(
                rank=index,
                title=f"{product_query} - {store.name}",
                url=f"{store.url.rstrip('/')}/{slug}",
                snippet=f"{formatted} · disponível",
            )
        )
    return hits


class DemoGoogleDiscoveryProvider(DiscoveryProvider):
    """Demo mode: mimics Google organic ranking without calling any API."""

    def supports_location(self, location: str) -> bool:
        return location.upper() == "BR"

    def discover_offers(
        self,
        *,
        product_query: str,
        location: str,
        marketplace_ids: list[str],
    ) -> list[ProviderOffer]:
        _ = build_google_query(product_query=product_query, marketplace_ids=marketplace_ids)
        if _FLAGSHIP_KEY in product_query.lower():
            hits = _FLAGSHIP_HITS
        else:
            hits = _generic_hits(product_query, marketplace_ids)

        return hits_to_offers(
            hits,
            allowed_marketplace_ids=marketplace_ids,
            location=location,
        )
