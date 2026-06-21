from dataclasses import dataclass
from urllib.parse import urlparse, urlunparse


@dataclass(frozen=True)
class Marketplace:
    id: str
    name: str
    url: str
    country: str
    search_domain: str


MARKETPLACES: dict[str, Marketplace] = {
    "magazine_luiza": Marketplace(
        id="magazine_luiza",
        name="Magazine Luiza",
        url="https://www.magazineluiza.com.br/",
        country="BR",
        search_domain="magazineluiza.com.br",
    ),
    "mercado_livre": Marketplace(
        id="mercado_livre",
        name="Mercado Livre",
        url="https://www.mercadolivre.com.br/",
        country="BR",
        search_domain="mercadolivre.com.br",
    ),
    "amazon_br": Marketplace(
        id="amazon_br",
        name="Amazon Brasil",
        url="https://www.amazon.com.br/",
        country="BR",
        search_domain="amazon.com.br",
    ),
    "americanas": Marketplace(
        id="americanas",
        name="Americanas",
        url="https://www.americanas.com.br/",
        country="BR",
        search_domain="americanas.com.br",
    ),
    "casas_bahia": Marketplace(
        id="casas_bahia",
        name="Casas Bahia",
        url="https://www.casasbahia.com.br/",
        country="BR",
        search_domain="casasbahia.com.br",
    ),
}

DEFAULT_MARKETPLACE_IDS: list[str] = list(MARKETPLACES.keys())

# Strip tracking/affiliate params so links stay neutral.
_STRIP_QUERY_KEYS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "tag",
    "ascsubtag",
    "ref",
    "pf_rd_p",
    "pf_rd_r",
    "linkCode",
}


def validate_marketplace_ids(marketplace_ids: list[str]) -> list[str]:
    if not marketplace_ids:
        raise ValueError("At least one marketplace is required")

    seen: set[str] = set()
    validated: list[str] = []
    for marketplace_id in marketplace_ids:
        key = marketplace_id.strip().lower()
        if key not in MARKETPLACES:
            allowed = ", ".join(sorted(MARKETPLACES))
            raise ValueError(f"Unknown marketplace '{marketplace_id}'. Allowed: {allowed}")
        if key not in seen:
            seen.add(key)
            validated.append(key)
    return validated


def marketplace_domains(marketplace_ids: list[str]) -> list[str]:
    return [MARKETPLACES[mid].search_domain for mid in marketplace_ids]


def match_marketplace(url: str, allowed_ids: list[str]) -> str | None:
    host = urlparse(url).netloc.lower().removeprefix("www.")
    for marketplace_id in allowed_ids:
        domain = MARKETPLACES[marketplace_id].search_domain
        if host == domain or host.endswith(f".{domain}"):
            return marketplace_id
    return None


def neutralize_url(url: str) -> str:
    parsed = urlparse(url)
    if not parsed.query:
        return url
    kept = []
    for part in parsed.query.split("&"):
        if "=" not in part:
            kept.append(part)
            continue
        key, _ = part.split("=", 1)
        if key.lower() not in _STRIP_QUERY_KEYS:
            kept.append(part)
    clean = parsed._replace(query="&".join(kept), fragment="")
    return urlunparse(clean)


def build_google_query(*, product_query: str, marketplace_ids: list[str]) -> str:
    terms = product_query.strip()
    site_filters = [f"site:{domain}" for domain in marketplace_domains(marketplace_ids)]
    if not site_filters:
        return terms
    return f"{terms} ({' OR '.join(site_filters)})"
