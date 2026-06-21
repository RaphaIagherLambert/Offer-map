"""Shared guest user for open-access / family testing (no registration)."""

from offer_map.db import User
from offer_map.marketplaces import DEFAULT_MARKETPLACE_IDS

GUEST_EMAIL = "open@guest.offer-map"


def get_or_create_guest_user(session) -> User:
    user = session.query(User).filter_by(email=GUEST_EMAIL).one_or_none()
    if user:
        return user

    user = User(
        email=GUEST_EMAIL,
        delivery_location="BR",
        marketplaces=DEFAULT_MARKETPLACE_IDS.copy(),
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
