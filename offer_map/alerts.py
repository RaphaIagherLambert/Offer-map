from datetime import datetime, timezone

from sqlalchemy.orm import Session

from offer_map.db import Notification, Offer, PriceAlert, User
from offer_map.notifications import send_notification


def check_alerts(session: Session) -> tuple[int, int]:
    alerts = session.query(PriceAlert).filter(PriceAlert.active.is_(True)).all()
    sent = 0

    for alert in alerts:
        user = session.get(User, alert.user_id)
        if not user:
            continue

        matching_offers = (
            session.query(Offer)
            .filter(
                Offer.user_product_id == alert.user_product_id,
                Offer.ships_to == user.delivery_location.upper(),
                Offer.in_stock.is_(True),
                Offer.price <= alert.max_price,
                Offer.currency == alert.currency,
            )
            .order_by(Offer.price.asc())
            .all()
        )
        allowed = set(user.marketplaces)
        matching_offers = [
            offer
            for offer in matching_offers
            if offer.source_type != "marketplace" or offer.provider in allowed
        ]

        for offer in matching_offers:
            if _already_notified(session, alert.id, offer.id):
                continue

            message = (
                f"Price alert: {offer.title} is {offer.currency} {offer.price:.2f} "
                f"(your target: {alert.currency} {alert.max_price:.2f}) at {offer.provider}. "
                f"{offer.url}"
            )
            send_notification(user.email, message)
            session.add(
                Notification(
                    user_id=user.id,
                    alert_id=alert.id,
                    offer_id=offer.id,
                    message=message,
                )
            )
            alert.last_triggered_at = datetime.now(timezone.utc)
            sent += 1

    session.commit()
    return len(alerts), sent


def _already_notified(session: Session, alert_id: int, offer_id: int) -> bool:
    return (
        session.query(Notification)
        .filter_by(alert_id=alert_id, offer_id=offer_id)
        .first()
        is not None
    )
