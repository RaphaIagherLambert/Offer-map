import hashlib
import re
from dataclasses import dataclass
from urllib.parse import urlparse

from offer_map.marketplaces import match_marketplace, neutralize_url
from offer_map.providers.base import ProviderOffer

_BRL_PRICE = re.compile(
    r"(?:R\$\s*|BRL\s*)(\d{1,3}(?:\.\d{3})*,\d{2}|\d+(?:,\d{2})?)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class SearchHit:
    rank: int
    title: str
    url: str
    snippet: str


def external_id_for_url(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()[:20]


def parse_brl_price(*texts: str) -> float | None:
    for text in texts:
        if not text:
            continue
        match = _BRL_PRICE.search(text)
        if not match:
            continue
        raw = match.group(1).replace(".", "").replace(",", ".")
        try:
            return float(raw)
        except ValueError:
            continue
    return None


def classify_source(url: str, marketplace_id: str | None) -> str:
    if marketplace_id:
        return "marketplace"
    host = urlparse(url).netloc.lower()
    if any(token in host for token in ("apple.com", "samsung.com", "sony.", "lg.com")):
        return "manufacturer"
    return "web"


def hits_to_offers(
    hits: list[SearchHit],
    *,
    allowed_marketplace_ids: list[str],
    location: str,
) -> list[ProviderOffer]:
    offers: list[ProviderOffer] = []
    seen_urls: set[str] = set()

    for hit in hits:
        clean_url = neutralize_url(hit.url)
        if clean_url in seen_urls:
            continue
        seen_urls.add(clean_url)

        marketplace_id = match_marketplace(clean_url, allowed_marketplace_ids)
        price = parse_brl_price(hit.title, hit.snippet)
        if price is None:
            continue

        provider = marketplace_id or urlparse(clean_url).netloc.lower().removeprefix("www.")
        offers.append(
            ProviderOffer(
                provider=provider,
                source_type=classify_source(clean_url, marketplace_id),
                external_id=external_id_for_url(clean_url),
                title=hit.title.strip(),
                url=clean_url,
                price=price,
                currency="BRL",
                in_stock=True,
                ships_to=location.upper(),
                is_promotion=False,
                promotion_label=None,
                search_rank=hit.rank,
                discovered_via="google_search",
            )
        )

    return offers
