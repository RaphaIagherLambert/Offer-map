from datetime import datetime, timezone

from sqlalchemy.orm import Session

from offer_map.db import HotProduct, Offer, User, UserProduct
from offer_map.hot_list import current_list_month, refresh_hot_list
from offer_map.marketplaces import DEFAULT_MARKETPLACE_IDS
from offer_map.providers import get_discovery_provider


def scan_all(
    session: Session,
    *,
    location: str | None = None,
    marketplace_ids: list[str] | None = None,
) -> tuple[int, int]:
    """Scan hot list + user products. Returns (items_scanned, offers_upserted)."""
    discovery = get_discovery_provider()
    upserted = 0
    selected_marketplaces = _resolve_marketplace_ids(session, marketplace_ids)
    scanned = 0

    month = current_list_month()
    hot_products = (
        session.query(HotProduct).filter_by(list_month=month).order_by(HotProduct.rank).all()
    )
    if not hot_products:
        refresh_hot_list(session, list_month=month)
        hot_products = (
            session.query(HotProduct).filter_by(list_month=month).order_by(HotProduct.rank).all()
        )

    for hot in hot_products:
        loc = location or "BR"
        if not discovery.supports_location(loc):
            continue
        scanned += 1
        fetched = discovery.discover_offers(
            product_query=hot.name,
            location=loc,
            marketplace_ids=selected_marketplaces,
        )
        for item in fetched:
            upserted += _upsert_hot_offer(session, hot.id, item)

    for product in session.query(UserProduct).all():
        target_locations = _resolve_user_locations(session, product.id, product.user_id, location)
        for loc in target_locations:
            if not discovery.supports_location(loc):
                continue
            scanned += 1
            user = session.get(User, product.user_id)
            marketplaces = user.marketplaces if user else selected_marketplaces
            fetched = discovery.discover_offers(
                product_query=product.name,
                location=loc,
                marketplace_ids=marketplaces,
            )
            for item in fetched:
                upserted += _upsert_user_offer(session, product.id, item)

    session.commit()
    return scanned, upserted


def _resolve_marketplace_ids(session: Session, marketplace_ids: list[str] | None) -> list[str]:
    if marketplace_ids:
        return marketplace_ids

    selected: set[str] = set()
    for user in session.query(User).all():
        selected.update(user.marketplaces)
    return sorted(selected) if selected else DEFAULT_MARKETPLACE_IDS.copy()


def _resolve_user_locations(
    session: Session,
    product_id: int,
    user_id: int,
    location: str | None,
) -> set[str]:
    if location:
        return {location.upper()}

    user = session.get(User, user_id)
    if user:
        return {user.delivery_location.upper()}

    rows = (
        session.query(Offer.ships_to)
        .filter(Offer.user_product_id == product_id)
        .distinct()
        .all()
    )
    found = {row[0] for row in rows}
    return found or {"BR"}


def filter_offers_for_user(offers: list[Offer], user: User) -> list[Offer]:
    allowed = set(user.marketplaces)
    return [
        offer
        for offer in offers
        if offer.source_type != "marketplace" or offer.provider in allowed
    ]


def sort_offers_impartial(offers: list[Offer]) -> list[Offer]:
    return sorted(
        offers,
        key=lambda offer: (
            offer.price,
            offer.search_rank if offer.search_rank is not None else 9999,
            offer.provider,
        ),
    )


def _upsert_hot_offer(session: Session, hot_product_id: int, item) -> int:
    return _upsert_offer(session, hot_product_id=hot_product_id, user_product_id=None, item=item)


def _upsert_user_offer(session: Session, user_product_id: int, item) -> int:
    return _upsert_offer(session, hot_product_id=None, user_product_id=user_product_id, item=item)


def _upsert_offer(
    session: Session,
    *,
    hot_product_id: int | None,
    user_product_id: int | None,
    item,
) -> int:
    now = datetime.now(timezone.utc)
    filters = {"provider": item.provider, "external_id": item.external_id}
    if hot_product_id is not None:
        filters["hot_product_id"] = hot_product_id
    else:
        filters["user_product_id"] = user_product_id

    existing = session.query(Offer).filter_by(**filters).one_or_none()
    if existing:
        existing.title = item.title
        existing.url = item.url
        existing.price = item.price
        existing.currency = item.currency
        existing.in_stock = item.in_stock
        existing.ships_to = item.ships_to
        existing.is_promotion = item.is_promotion
        existing.promotion_label = item.promotion_label
        existing.source_type = item.source_type
        existing.search_rank = item.search_rank
        existing.discovered_via = item.discovered_via
        existing.fetched_at = now
        return 1

    session.add(
        Offer(
            hot_product_id=hot_product_id,
            user_product_id=user_product_id,
            provider=item.provider,
            source_type=item.source_type,
            external_id=item.external_id,
            title=item.title,
            url=item.url,
            price=item.price,
            currency=item.currency,
            in_stock=item.in_stock,
            ships_to=item.ships_to,
            is_promotion=item.is_promotion,
            promotion_label=item.promotion_label,
            search_rank=item.search_rank,
            discovered_via=item.discovered_via,
            fetched_at=now,
        )
    )
    return 1
